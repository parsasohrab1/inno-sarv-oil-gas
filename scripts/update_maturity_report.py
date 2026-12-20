"""Merge independently benchmarked estimators into the live research-maturity API report."""
import json
from pathlib import Path
import joblib, pandas as pd
from scipy.stats import spearmanr
from sklearn.model_selection import GroupShuffleSplit
from sklearn.ensemble import RandomForestRegressor
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
ROOT=Path(__file__).resolve().parents[1]; SRC=ROOT/"data"/"real"/"sources"; OUT=ROOT/"data"/"real"/"derived"; MODELS=ROOT/"data"/"real"/"models"
report=json.loads((OUT/"research_maturity_report.json").read_text(encoding="utf-8"))
bench=json.loads((OUT/"model_benchmark_report.json").read_text(encoding="utf-8"))
p=next(SRC.glob("Curated data*.xlsx")); df=pd.read_excel(p); df.columns=[str(c).strip() for c in df.columns]
target="STY [mgMeOH h-1 gcat-1]"; group="Reference DOI"; feats=[c for c in df if c not in {target,group,"Unnamed: 23"}]
d=df.dropna(subset=[target,group]).copy(); y=pd.to_numeric(d[target],errors="coerce"); ok=y.notna(); d=d.loc[ok]; y=y.loc[ok]
X=d[feats].copy()
for c in X.select_dtypes(exclude=[__import__("numpy").number]).columns: X[c]=X[c].fillna("__missing__").astype(str)
tr,te=next(GroupShuffleSplit(n_splits=1,test_size=.22,random_state=42).split(X,y,groups=d[group]))
nums=X.select_dtypes(include=[__import__("numpy").number]).columns.tolist(); cats=[c for c in X if c not in nums]; tx=[]
if nums: tx.append(("num",SimpleImputer(strategy="median"),nums))
if cats: tx.append(("cat",Pipeline([("imp",SimpleImputer(strategy="most_frequent")),("oh",OneHotEncoder(handle_unknown="ignore"))]),cats))
eval_model=Pipeline([("prep",ColumnTransformer(tx)),("model",RandomForestRegressor(n_estimators=350,min_samples_leaf=2,max_features=.9,random_state=42,n_jobs=-1))])
eval_model.fit(X.iloc[tr],y.iloc[tr]); pred=eval_model.predict(X.iloc[te])
selected=bench["performance"]["selected"]; raw=bench["performance"]["benchmark"][selected]
perf={"mae":raw["MAE"],"rmse":raw["RMSE"],"r2":raw["R2"],"spearman":float(spearmanr(y.iloc[te],pred).statistic),"n_test":raw["n_test"],"n_total":int(len(d)),"n_train":int(len(tr)),"groups_total":int(d[group].nunique()),"groups_test":int(d.iloc[te][group].nunique()),"split":"fixed DOI group holdout; evaluation model fitted on training DOIs only","benchmark":bench["performance"]["benchmark"],"selected_model":selected}
report["models"]["performance"]=perf
tep_path=OUT/"tep_model_benchmark.json"
if tep_path.exists():
    tep=json.loads(tep_path.read_text(encoding="utf-8")); report["models"]["plant_monitoring"].update(tep["selected_metrics"])
    report["models"]["plant_monitoring"].update({"selected_model":tep["selected"],"benchmark":tep["benchmark"],"selection_metric":"Macro-F1 then balanced accuracy; chronological holdout","rows":tep["rows"],"features":tep["features"],"classes":tep["classes"],"train":tep["train"],"test":tep["test"],"split":tep["split"],"note":tep["note"]})
report["model_benchmark_artifacts"]=["model_benchmark_report.json","tep_model_benchmark.json"]
report["summary"]["industrial_trl5_claimed"]=False
(OUT/"research_maturity_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
md=ROOT/"docs"/"RESEARCH-MATURITY-2026-12-19.md"; txt=md.read_text(encoding="utf-8")
txt=txt.replace("MAE: 86.8136 mgMeOH h-1 gcat-1","MAE: %.4f mgMeOH h-1 gcat-1"%perf["mae"]).replace("RMSE: 163.5932","RMSE: %.4f"%perf["rmse"]).replace("R²: 0.5017","R²: %.4f"%perf["r2"]).replace("Spearman: 0.7015","Spearman: %.4f"%perf["spearman"])
txt += "\n\n## مقایسه مستقل مدل‌ها — 2026-12-20\n\nپیش‌بینی STY: مدل منتخب %s؛ MAE=%.4f، RMSE=%.4f، R²=%.4f و Spearman=%.4f در همان holdout گروهی DOI؛ مدل ارزیابی فقط روی DOIهای آموزش fit شده است.\n\n"%(selected,perf["mae"],perf["rmse"],perf["r2"],perf["spearman"])
txt += "| مدل STY | MAE | RMSE | R² |\n|---|---:|---:|---:|\n"
for k,v in perf["benchmark"].items(): txt += "| %s | %.4f | %.4f | %.4f |\n"%(k,v["MAE"],v["RMSE"],v["R2"])
if tep_path.exists():
    t=report["models"]["plant_monitoring"]; txt += "\nمدل پایش TEP منتخب: %s؛ accuracy=%.4f، balanced accuracy=%.4f، Macro-F1=%.4f. این نتایج فقط برای زیرمجموعه شبیه‌سازی‌شده TEP است.\n\n"%(t["selected_model"],t["accuracy"],t["balanced_accuracy"],t["macro_f1"])
    txt += "| مدل TEP | Accuracy | Balanced accuracy | Macro-F1 |\n|---|---:|---:|---:|\n"
    for k,v in t["benchmark"].items(): txt += "| %s | %.4f | %.4f | %.4f |\n"%(k,v["accuracy"],v["balanced_accuracy"],v["macro_f1"])
txt += "\nآخرین به‌روزرسانی گزارش پژوهشی: 2026-12-20. این مقایسه‌ها TRL صنعتی را افزایش نمی‌دهند؛ اعتبارسنجی مستقل و عملیاتی همچنان لازم است.\n"
md.write_text(txt,encoding="utf-8")
print(json.dumps({"performance":perf,"plant_monitoring":report["models"]["plant_monitoring"]},ensure_ascii=False,indent=2))
