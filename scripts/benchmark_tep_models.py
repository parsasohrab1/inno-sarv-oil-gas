"""TEP benchmark including the original accepted baseline; chronological holdout."""
import json
from pathlib import Path
import joblib, pandas as pd
from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score
ROOT=Path(__file__).resolve().parents[1]; SRC=ROOT/"data"/"real"/"sources"; OUT=ROOT/"data"/"real"/"derived"; MODELS=ROOT/"data"/"real"/"models"
p=SRC/"tep_python_1year.csv"; df=pd.read_csv(p,sep=";"); lab="STATUS"; feats=[c for c in df if c.startswith("XMEAS(") or c.startswith("XMV(")]
d=df[feats+[lab]].apply(pd.to_numeric,errors="coerce").dropna(); X,y=d[feats],d[lab].astype(int); cut=int(.7*len(d)); Xtr,Xte=X.iloc[:cut],X.iloc[cut:]; ytr,yte=y.iloc[:cut],y.iloc[cut:]
models={
 "Original_RF_160_balanced_subsample":RandomForestClassifier(n_estimators=160,min_samples_leaf=2,class_weight="balanced_subsample",random_state=42,n_jobs=-1),
 "RF_240_balanced_subsample_sqrt":RandomForestClassifier(n_estimators=240,min_samples_leaf=2,class_weight="balanced_subsample",random_state=42,n_jobs=-1),
 "RF_240_balanced_subsample_08":RandomForestClassifier(n_estimators=240,min_samples_leaf=2,class_weight="balanced_subsample",max_features=.8,random_state=42,n_jobs=-1),
 "ExtraTrees_240_balanced_sqrt":ExtraTreesClassifier(n_estimators=240,min_samples_leaf=2,class_weight="balanced",random_state=42,n_jobs=-1)
}
scores={}
for name,m in models.items():
 m.fit(Xtr,ytr); pred=m.predict(Xte)
 scores[name]={"accuracy":float(accuracy_score(yte,pred)),"balanced_accuracy":float(balanced_accuracy_score(yte,pred)),"macro_f1":float(f1_score(yte,pred,average="macro",zero_division=0))}
best=max(scores,key=lambda k:(scores[k]["macro_f1"],scores[k]["balanced_accuracy"]))
m=models[best]; m.fit(X,y)
joblib.dump({"model":m,"features":feats,"label":lab,"evaluation":scores[best],"benchmark":scores,"selected_by":"macro-F1 then balanced accuracy on fixed chronological holdout"},MODELS/"plant_monitoring_tep.joblib")
pout={"benchmark":scores,"selected":best,"selected_metrics":scores[best],"rows":int(len(d)),"features":len(feats),"classes":int(y.nunique()),"train":int(cut),"test":int(len(d)-cut),"split":"chronological 70/30","note":"Partial simulated TEP subset only; no Sarv data or operational inference."}
(OUT/"tep_model_benchmark.json").write_text(json.dumps(pout,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(pout,ensure_ascii=False,indent=2))
