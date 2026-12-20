"""Independent model benchmark: grouped catalyst performance and chronological TEP monitoring."""
import json, warnings
from pathlib import Path
import joblib, numpy as np, pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import ExtraTreesRegressor, RandomForestRegressor, ExtraTreesClassifier, RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score, balanced_accuracy_score, f1_score, accuracy_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
warnings.filterwarnings("ignore")
ROOT=Path(__file__).resolve().parents[1]; SRC=ROOT/"data"/"real"/"sources"; OUT=ROOT/"data"/"real"/"derived"; MODELS=ROOT/"data"/"real"/"models"
OUT.mkdir(parents=True,exist_ok=True)
def build_pipe(X, model):
    nums=X.select_dtypes(include=[np.number]).columns.tolist(); cats=[c for c in X if c not in nums]; tx=[]
    if nums: tx.append(("num",SimpleImputer(strategy="median"),nums))
    if cats: tx.append(("cat",Pipeline([("imp",SimpleImputer(strategy="most_frequent")),("oh",OneHotEncoder(handle_unknown="ignore"))]),cats))
    return Pipeline([("prep",ColumnTransformer(tx)),("model",model)])
def main():
    report={"warning":"Research benchmark only; no operating recommendations or TRL 5 claim."}
    # STY: identical DOI-group holdout across candidate estimators.
    f=next(SRC.glob("Curated data*.xlsx")); df=pd.read_excel(f); df.columns=[str(c).strip() for c in df.columns]
    target="STY [mgMeOH h-1 gcat-1]"; group="Reference DOI"; feats=[c for c in df if c not in {target,group,"Unnamed: 23"}]
    d=df.dropna(subset=[target,group]).copy(); y=pd.to_numeric(d[target],errors="coerce"); ok=y.notna(); d=d.loc[ok]; y=y.loc[ok]
    X=d[feats].copy()
    for c in X.select_dtypes(exclude=[np.number]).columns: X[c]=X[c].fillna("__missing__").astype(str)
    tr,te=next(GroupShuffleSplit(n_splits=1,test_size=.22,random_state=42).split(X,y,groups=d[group]))
    candidates={
      "ExtraTrees":ExtraTreesRegressor(n_estimators=350,min_samples_leaf=2,max_features=.9,random_state=42,n_jobs=-1),
      "RandomForest":RandomForestRegressor(n_estimators=350,min_samples_leaf=2,max_features=.9,random_state=42,n_jobs=-1),
      "RandomForest_sqrt":RandomForestRegressor(n_estimators=350,min_samples_leaf=2,max_features=0.7,random_state=42,n_jobs=-1)
    }
    scores={}
    for name,est in candidates.items():
        m=build_pipe(X,est); m.fit(X.iloc[tr],y.iloc[tr]); p=m.predict(X.iloc[te])
        scores[name]={"MAE":float(mean_absolute_error(y.iloc[te],p)),"RMSE":float(mean_squared_error(y.iloc[te],p)**.5),"R2":float(r2_score(y.iloc[te],p)),"n_test":int(len(te)),"test_DOIs":int(d.iloc[te][group].nunique())}
    best=min(scores,key=lambda k:scores[k]["MAE"])
    final=build_pipe(X,candidates[best]); final.fit(X,y)
    joblib.dump({"model":final,"features":feats,"target":target,"evaluation":scores[best],"benchmark":scores,"selected_by":"lowest DOI-group holdout MAE"},MODELS/"performance_sty_grouped.joblib")
    report["performance"]={"benchmark":scores,"selected":best,"selection_metric":"lowest MAE on fixed DOI-group holdout","holdout_DOIs":int(d.iloc[te][group].nunique()),"note":"No cross-study prospective validation; selected model is research-only."}
    # TEP: same chronological split, class-balanced candidates.
    p=SRC/"tep_python_1year.csv"; tep=pd.read_csv(p,sep=";"); lab="STATUS"; fc=[c for c in tep if c.startswith("XMEAS(") or c.startswith("XMV(")]
    dat=tep[fc+[lab]].apply(pd.to_numeric,errors="coerce").dropna(); xx,yy=dat[fc],dat[lab].astype(int); cut=int(.7*len(dat)); xtr,xte=xx.iloc[:cut],xx.iloc[cut:]; ytr,yte=yy.iloc[:cut],yy.iloc[cut:]
    clf_candidates={
      "ExtraTrees_balanced":ExtraTreesClassifier(n_estimators=240,min_samples_leaf=2,class_weight="balanced",max_features=.8,random_state=42,n_jobs=-1),
      "RandomForest_balanced":RandomForestClassifier(n_estimators=240,min_samples_leaf=2,class_weight="balanced_subsample",max_features=.8,random_state=42,n_jobs=-1)
    }
    cs={}
    for name,est in clf_candidates.items():
        est.fit(xtr,ytr); pr=est.predict(xte)
        cs[name]={"accuracy":float(accuracy_score(yte,pr)),"balanced_accuracy":float(balanced_accuracy_score(yte,pr)),"macro_f1":float(f1_score(yte,pr,average="macro",zero_division=0))}
    bestc=max(cs,key=lambda k:(cs[k]["macro_f1"],cs[k]["balanced_accuracy"]))
    bestmodel=clf_candidates[bestc]; bestmodel.fit(xx,yy)
    joblib.dump({"model":bestmodel,"features":fc,"label":lab,"evaluation":cs[bestc],"benchmark":cs,"selected_by":"macro-F1 then balanced accuracy on chronological holdout"},MODELS/"plant_monitoring_tep.joblib")
    report["plant_monitoring"]={"benchmark":cs,"selected":bestc,"selected_metrics":cs[bestc],"rows":int(len(dat)),"features":len(fc),"classes":int(yy.nunique()),"train":int(cut),"test":int(len(dat)-cut),"split":"chronological 70/30","note":"Partial simulated TEP subset only; no Sarv data or operational inference."}
    (OUT/"model_benchmark_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    lines=["# گزارش مقایسه مدل‌ها — CatalystMind","","این گزارش پژوهشی است و مجوز کنترل یا توصیه عملیاتی نیست.","","## پیش‌بینی STY","", "| مدل | MAE | RMSE | R² |","|---|---:|---:|---:|"]
    for k,v in scores.items(): lines.append(f"| {k} | {v['MAE']:.4f} | {v['RMSE']:.4f} | {v['R2']:.4f} |")
    lines += ["",f"مدل منتخب: **{best}** بر اساس کمترین MAE در holdout گروهی DOI.","","## پایش TEP","", "| مدل | Accuracy | Balanced accuracy | Macro-F1 |","|---|---:|---:|---:|"]
    for k,v in cs.items(): lines.append(f"| {k} | {v['accuracy']:.4f} | {v['balanced_accuracy']:.4f} | {v['macro_f1']:.4f} |")
    lines += ["",f"مدل منتخب: **{bestc}** بر اساس Macro-F1 و سپس Balanced accuracy در split زمانی.","","محدودیت: benchmark TEP ناقص و شبیه‌سازی‌شده است؛ هیچ اعتبارسنجی روی واحد سرو انجام نشده است."]
    (OUT/"model_benchmark_report.md").write_text("\n".join(lines),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__": main()
