"""Research-only data/model pipeline for CatalystMind modules."""
import hashlib, json, warnings
from pathlib import Path
import joblib, numpy as np, pandas as pd
from scipy.stats import spearmanr
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import ExtraTreesRegressor, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupShuffleSplit, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
warnings.filterwarnings("ignore")
ROOT=Path(__file__).resolve().parents[1]; SRC=ROOT/"data"/"real"/"sources"
OUT=ROOT/"data"/"real"/"derived"; MODELS=ROOT/"data"/"real"/"models"
OUT.mkdir(parents=True,exist_ok=True); MODELS.mkdir(parents=True,exist_ok=True)

def digest(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""): h.update(b)
 return h.hexdigest()
def regmetrics(y,p):
 return {"n_test":int(len(y)),"mae":float(mean_absolute_error(y,p)),
 "rmse":float(mean_squared_error(y,p)**.5),"r2":float(r2_score(y,p)),
 "spearman":float(spearmanr(y,p).statistic)}
def pipe(X,model):
 nums=X.select_dtypes(include=[np.number]).columns.tolist(); cats=[c for c in X if c not in nums]
 tx=[]
 if nums: tx.append(("num",SimpleImputer(strategy="median"),nums))
 if cats: tx.append(("cat",Pipeline([("imp",SimpleImputer(strategy="most_frequent")),("oh",OneHotEncoder(handle_unknown="ignore"))]),cats))
 return Pipeline([("prep",ColumnTransformer(tx)),("model",model)])
def et(seed=42): return ExtraTreesRegressor(n_estimators=300,min_samples_leaf=2,max_features=.9,random_state=seed,n_jobs=-1)
def grouped(df,target,group,features,artifact):
 d=df.dropna(subset=[target,group]).copy(); y=pd.to_numeric(d[target],errors="coerce"); ok=y.notna(); d=d.loc[ok]; y=y.loc[ok]; X=d[features].copy()
 for c in X.select_dtypes(exclude=[np.number]).columns: X[c]=X[c].fillna("__missing__").astype(str)
 tr,te=next(GroupShuffleSplit(n_splits=1,test_size=.22,random_state=42).split(X,y,groups=d[group]))
 m=pipe(X,et()); m.fit(X.iloc[tr],y.iloc[tr]); pred=m.predict(X.iloc[te])
 met=regmetrics(y.iloc[te],pred); met.update({"n_total":len(d),"n_train":len(tr),"groups_total":d[group].nunique(),"groups_test":d.iloc[te][group].nunique(),"split":"group holdout by "+group})
 full=pipe(X,et()); full.fit(X,y)
 joblib.dump({"model":full,"features":features,"target":target,"evaluation":met},MODELS/(artifact+".joblib"))
 return met,full,d,X

def main():
 report={"generated_utc":pd.Timestamp.utcnow().isoformat(),"industrial_trl5_claim":False,"datasets":{},"models":{},"notes":["Research metrics only; no synthetic records used.","No industrial customer data or external industrial validation.","Different reaction/catalyst families are not pooled without transfer validation."]}
 from cmai.realdata import load_themecat,load_msr_results,load_msr_longterm,load_ni_tos,load_ni_temperature,load_pd_tos
 base=[
 ("TheMeCat","TheMeCat_v1.csv","10.5281/zenodo.17085762",len(load_themecat()),["twin","performance","optimize","rnd"]),
 ("MSR-CSM","msr_csm_results.csv","10.5281/zenodo.16569478",len(load_msr_results())+len(load_msr_longterm(10000)),["performance","deactivation","twin"]),
 ("Ni-methanation","ni_methanation_fig4.csv","10.5281/zenodo.20543348",len(load_ni_tos())+len(load_ni_temperature()),["performance","deactivation","plants"]),
 ("Pd-CeO2-TOS","pd_ceo2_tos","10.4121/f61835a1-eb88-4c77-9f4a-300fd75604e5",len(load_pd_tos()),["deactivation","plants"])]
 for name,file,doi,n,mods in base:
  p=SRC/file; report["datasets"][name]={"file":file,"rows":int(n),"doi":doi,"license":"CC BY 4.0","role":mods,"sha256":digest(p) if p.is_file() else None}
 # Performance and research formulation / BET proxy models
 p=next(SRC.glob("Curated data*.xlsx")); df=pd.read_excel(p); df.columns=[str(c).strip() for c in df.columns]
 target="STY [mgMeOH h-1 gcat-1]"; group="Reference DOI"
 feats=[c for c in df if c not in {target,group,"Unnamed: 23"}]
 sty,sm,d,X=grouped(df,target,group,feats,"performance_sty_grouped")
 qf=[c for c in ["Family","Metal Loading [wt.%]","CR Metal [pm]","Support 1","MW Support 1 [g mol-1]","Name of Support2","MW of Support 2 [g mol-1]","Name of Support 3","MW of Support 3 [g mol-1]","Total MW of Support [g mol-1]","Promoter 1","Promoter 1 loading [wt.%]","Promoter 2","Promoter 2 loading [wt.%]","Calcination Temperature [K]","Calcination duration [h]"] if c in df]
 bet,bm,_,_=grouped(df,"SBET [m2 g-1]",group,qf,"quality_bet_grouped")
 report["datasets"]["methanol_ml_curated"]={"file":p.name,"rows":len(df),"doi_groups":df[group].nunique(),"doi":"10.5281/zenodo.6475435","license":"CC BY 4.0","sha256":digest(p),"role":["performance","optimize","rnd","quality"],"note":"Observed workbook count is 1,234 rows; do not replace with article-level 1,425 claim."}
 report["models"]["performance"]=sty
 report["models"]["quality"]={**bet,"target":"BET m2/g","scope":"BET proxy from composition/preparation descriptors; not full factory QC"}
 # retrospective literature shortlist only
 pred=sm.predict(X); forest=sm.named_steps["model"]; tx=sm.named_steps["prep"].transform(X)
 tree=np.vstack([t.predict(tx) for t in forest.estimators_[:80]])
 cols=[c for c in [group,"Family","Support 1","Metal Loading [wt.%]","Temperature [K]","Pressure [Mpa]"] if c in d]
 rank=d[cols].copy(); rank["predicted_STY"]=pred; rank["ensemble_spread"]=tree.std(axis=0); rank["score"]=pred+.25*tree.std(axis=0)
 rank.sort_values("score",ascending=False).head(30).to_csv(OUT/"research_candidate_ranking.csv",index=False,encoding="utf-8-sig")
 report["models"]["rnd"]={"rows_ranked":30,"method":"retrospective published-row ranking","prospective_validation":False}
 report["models"]["optimization"]={"base_model":"performance","metrics":sty,"method":"offline surrogate restricted to observed data support","gain_claimed":False}
 # Berty-type DME digital twin
 p=SRC/"dme_experimental_data_kinetic_studies.csv"; dme=pd.read_csv(p)
 f=["Reaction_System","T_K","P_bar","m_cat_MeOH_g","m_cat_DME_g","F_feed_1e-5_mol_s","x_N2_feed","x_H2_feed","x_CO2_feed","x_MeOH_feed"]
 targets=["x_CO2_product","x_MeOH_product","x_DME_product"]
 tr,te=train_test_split(np.arange(len(dme)),test_size=.22,random_state=42,stratify=dme.Reaction_System)
 mods={}; met={}
 for i,t in enumerate(targets):
  m=pipe(dme[f],et(42+i)); y=dme[t]; m.fit(dme[f].iloc[tr],y.iloc[tr]); met[t]=regmetrics(y.iloc[te],m.predict(dme[f].iloc[te])); mods[t]=m
 joblib.dump({"models":mods,"features":f,"targets":targets},MODELS/"digital_twin_dme_reactor.joblib")
 audit_path=OUT/"dme_supplemental_audit.json"
 audit=json.loads(audit_path.read_text(encoding="utf-8")) if audit_path.exists() else {}
 supp=int(audit.get("supplementary_experimental_rows",0)); eqn=int(audit.get("equilibrium_reference_points",0))
 report["datasets"]["dme_berty_type"]={"file":p.name,"rows":len(dme)+supp,"main_campaign_rows":len(dme),"supplementary_experimental_rows":supp,"equilibrium_reference_points":eqn,"systems":{str(k):int(v) for k,v in dme.Reaction_System.value_counts().items()},"doi":"10.14279/depositonce-26843","license":"CC BY 4.0","sha256":digest(p),"note":"181 reconciled main-campaign steady-state measurements plus 50 supplementary experimental points; 27 equilibrium references. Not raw instrument readings."}
 report["datasets"]["dme_supplemental"]={"files":["methanol_synthesis_extended_T.csv","dme_synthesis_extended_T.csv","tandem_catalyst_configuration_comparison.csv","tandem_stirrer_speed_effect.csv"],"rows":supp,"equilibrium_reference_points":eqn,"audit_file":"dme_supplemental_audit.json","training_eligible":False,"note":"Held aside from main model training for sensitivity and thermodynamic consistency checks."}
 report["models"]["digital_twin"]={"training_rows":len(dme),"test_rows":len(te),"split":"stratified 78/22 by reaction system","targets":met,"supplementary_audit":audit.get("sweeps",{}),"limit":"small lab dataset; supplementary sweeps held aside; external reactor validation required"}
 # time-series deactivation holdout: future 30% per series
 from cmai.realdata import load_ni_tos,load_pd_tos,load_msr_longterm
 rec=[]
 for r in load_pd_tos(): rec.append(("Pd-CeO2",str(r["shape"])+str(r["temperature"]),r["tos_h"],r["conversion"]))
 for r in load_ni_tos():
  v=float(r["conversion"]); rec.append(("Ni-methanation",str(r["catalyst"]),r["tos_h"],v/100 if v>1.5 else v))
 for r in load_msr_longterm(10000): rec.append(("MSR-CSM","longterm",r["tos_h"],r["conversion"]))
 ts=pd.DataFrame(rec,columns=["source","series","tos","activity"])
 rows=[]
 for (s,n),g in ts.groupby(["source","series"]):
  g=g.dropna().sort_values("tos")
  if len(g)<12 or g.tos.nunique()<5: continue
  cut=max(6,int(len(g)*.7)); a,b=g.iloc[:cut],g.iloc[cut:]
  m=LinearRegression().fit(a[["tos"]],a.activity); pr=m.predict(b[["tos"]]); base=np.repeat(a.activity.iloc[-1],len(b))
  rows.append({"source":s,"series":n,"train":len(a),"test":len(b),"linear_mae":mean_absolute_error(b.activity,pr),"persistence_mae":mean_absolute_error(b.activity,base),"slope_per_hour":float(m.coef_[0])})
 pd.DataFrame(rows).to_csv(OUT/"deactivation_temporal_holdout.csv",index=False)
 report["models"]["deactivation"]={"series":len(rows),"test_points":int(sum(x["test"] for x in rows)),"linear_mae_mean":float(np.mean([x["linear_mae"] for x in rows])),"persistence_mae_mean":float(np.mean([x["persistence_mae"] for x in rows])),"series_better_than_persistence":sum(x["linear_mae"]<x["persistence_mae"] for x in rows),"split":"first 70% train, last 30% future holdout per series","rul":"not estimated; no consistent run-to-failure endpoint","status":"linear trend underperformed persistence baseline; no improved predictive deactivation model is accepted"}
 # TEP process monitoring, chronological split
 p=SRC/"tep_python_1year.csv"; tep=pd.read_csv(p,sep=";"); lab="STATUS"; fc=[c for c in tep if c.startswith("XMEAS(") or c.startswith("XMV(")]
 dat=tep[fc+[lab]].apply(pd.to_numeric,errors="coerce").dropna(); xx,yy=dat[fc],dat[lab].astype(int); cut=int(.7*len(dat))
 clf=RandomForestClassifier(n_estimators=160,min_samples_leaf=2,class_weight="balanced_subsample",random_state=42,n_jobs=-1)
 clf.fit(xx.iloc[:cut],yy.iloc[:cut]); pp=clf.predict(xx.iloc[cut:]); mon={"rows":len(dat),"features":len(fc),"classes":int(yy.nunique()),"train":cut,"test":len(dat)-cut,"split":"chronological 70/30","accuracy":accuracy_score(yy.iloc[cut:],pp),"balanced_accuracy":balanced_accuracy_score(yy.iloc[cut:],pp),"macro_f1":f1_score(yy.iloc[cut:],pp,average="macro",zero_division=0),"note":"simulated Tennessee Eastman benchmark, not SARV plant data; this downloaded subset has 27,103 usable rows, not the 175,200 described in the README"}
 joblib.dump({"model":clf,"features":fc,"label":lab,"evaluation":mon},MODELS/"plant_monitoring_tep.joblib")
 report["datasets"]["tep_monitoring"]={"file":p.name,"rows":len(dat),"sha256":digest(p),"source":"github.com/anasouzac/new_tep_datasets","license":"redistribution terms require verification","role":["plants"],"note":"The downloaded file contains 27,103 usable rows, while the repository README describes 175,200 rows; this local copy is treated as a partial subset."}
 report["models"]["plant_monitoring"]=mon
 # Structured literature evidence, not an ML training set
 rows=[
 ["REGEN-001","CoMo/Al2O3","industrial ULSD HDS; ~2.5 years","oxidative regeneration",70,85,"70–85% initial activity restored","10.1016/j.fuproc.2018.01.008"],
 ["REGEN-002","CoMo/Al2O3","same study","organic acid/glycol/DMSO rejuvenation",None,None,"complete restoration reported; no numeric percentage assigned","10.1016/j.fuproc.2018.01.008"],
 ["REGEN-003","V2O5-WO3/TiO2","tail-end SCR waste-incineration plant","thermal regeneration in air",87,87,"87% original SCR rate at 200 C","10.3390/catal9050464"],
 ["REGEN-004","V2O5-WO3/TiO2","same study","water washing at room temperature",None,None,"almost complete low-temperature SCR activity recovery","10.3390/catal9050464"],
 ["REGEN-005","NiMo/Al2O3","commercial shale-oil hydrogenation catalyst","oxidative coke burnoff vs H2/solvent",None,None,"low-O2 oxidative burnoff more effective; promoter loss risk reported","10.1021/ie970498m"],
 ["REGEN-006","ZSM-5","catalytic fast pyrolysis","oxidative regeneration at >=650 C",None,None,"regeneration temperature effects studied; no numeric recovery extracted","10.1016/j.cattod.2018.06.025"]]
 pd.DataFrame(rows,columns=["id","catalyst","history","treatment","recovery_min_pct","recovery_max_pct","finding","doi"]).to_csv(OUT/"regeneration_literature_evidence.csv",index=False,encoding="utf-8-sig")
 report["datasets"]["regeneration_literature"]={"file":"regeneration_literature_evidence.csv","rows":len(rows),"training_eligible":False,"role":["regen"],"note":"heterogeneous literature evidence; not pooled for ML"}
 report["models"]["regeneration"]={"status":"literature evidence only","paired_cycle_samples":0,"ml_training":False,"reason":"no standardized fresh/spent/regenerated paired dataset"}
 # CatCost official costing workbook
 p=SRC/"CatCost_v1-1-1.xlsx"; z=SRC/"CatCost_v1-1-1.zip"
 invp=OUT/"catcost_workbook_inventory.json"; inv=json.loads(invp.read_text(encoding="utf-8")) if invp.exists() else {}
 report["datasets"]["catcost"]={"files":[{"file":p.name,"bytes":p.stat().st_size,"sha256":digest(p)},{"file":z.name,"bytes":z.stat().st_size,"sha256":digest(z)}],"version":"1.1.1","source":"https://catcost.chemcatbio.org/downloads","role":["economics"],"inventory_file":invp.name if inv else None,"inventory":{"sheets":inv.get("sheet_count"),"cells":inv.get("cell_count"),"formulas":inv.get("formula_count")} if inv else {},"note":"official workbook; OOXML structure inspected where available; no cost outputs recalculated"}
 report["datasets"]["berty_edmond_pending"]={"file":None,"rows":0,"doi":"10.17617/3.ANXNFF","status":"metadata identified; Edmond API/page returned HTTP 403; raw files not downloaded","license":"file-level license not verified"}
 report["datasets"]["wgs_8715_pending"]={"file":None,"rows":0,"doi":"10.1016/j.jiec.2026.06.008","status":"article reports 8,715 records from 172 studies; raw table and redistribution license not obtained","license":"not verified"}
 # Independent 2023 WGS repository dataset; retain reaction-family separation and license warning.
 wgs_bench_path=OUT/"wgs_2023_groupcv_benchmark.json"
 if wgs_bench_path.exists():
  wgs=json.loads(wgs_bench_path.read_text(encoding="utf-8"))
  wb=next(x for x in wgs["models"] if x["model"]==wgs["best_nonbaseline_by_rmse"])
  report["datasets"]["wgs_chattoraj_2023_local"]={"file":"WGS_dataset_Chattoraj_2023.xlsx","rows":wgs["valid_rows_after_filter"],"raw_rows":wgs["raw_workbook_shape"][0],"study_groups":wgs["study_groups_after_filter"],"features":wgs["features_used"],"doi":"10.1021/acscatal.3c04467","source":"https://github.com/jjchat/ML_FOR_WGS2","license":wgs["license"],"sha256":wgs["source_sha256"],"role":["optimize"],"note":"Separate WGS research dataset; thermodynamic filter applied; not the 2026 8,715-record corpus and not Sarv data."}
  report["models"]["wgs_optimization"]={"dataset":"wgs_chattoraj_2023_local","selected_model":wb["model"],"mae":wb["mae"],"rmse":wb["rmse"],"r2":wb["r2"],"spearman":wb["spearman"],"rows":wgs["valid_rows_after_filter"],"raw_rows":wgs["raw_workbook_shape"][0],"features":wgs["features_used"],"study_groups":wgs["study_groups_after_filter"],"split":wgs["cv"],"benchmark":{x["model"]:{"MAE":x["mae"],"RMSE":x["rmse"],"R2":x["r2"],"Spearman":x["spearman"]} for x in wgs["models"]},"license_warning":True,"industrial_validation":False,"note":"Research-only WGS benchmark; not transferable to methanol synthesis or Sarv plant without separate validation."}
 report["models"]["economics"]={"status":"CatCost 1.1.1 workbook structurally inspected; no SARV-specific cost prediction or recalculated outputs","inputs":["raw material prices","batch size and synthesis route","equipment CapEx","labor and utilities","yield/scrap","regeneration/replacement","downtime","spent catalyst recovery/disposal"],"financial_metrics_computed":False}
 # Provisional module-level research stage, not formal certification
 mp={"twin":(3,"Berty-type laboratory surrogate"),"performance":(3,"grouped DOI holdout"),"deactivation":(2,"linear trend did not beat persistence baseline; no RUL"),"optimize":(2,"surrogate is only moderately predictive; no prospective experiment or gain"),"rnd":(2,"retrospective ranking only; no prospective experiments"),"quality":(2,"BET proxy; no factory QC labels"),"regen":(2,"literature evidence only"),"plants":(2,"partial TEP subset with weak macro-F1; no SARV data"),"economics":(2,"CatCost reference; no company cost inputs")}
 dm={"twin":["dme_berty_type","methanol_ml_curated","TheMeCat"],"performance":["methanol_ml_curated","TheMeCat","MSR-CSM","Ni-methanation"],"deactivation":["Ni-methanation","Pd-CeO2-TOS","MSR-CSM"],"optimize":["methanol_ml_curated","dme_berty_type","TheMeCat"],"rnd":["methanol_ml_curated","TheMeCat"],"quality":["methanol_ml_curated"],"regen":["regeneration_literature"],"plants":["tep_monitoring","Ni-methanation","Pd-CeO2-TOS"],"economics":["catcost","regeneration_literature"]}
 if "wgs_chattoraj_2023_local" in report["datasets"]: dm["optimize"].append("wgs_chattoraj_2023_local")
 report["module_registry"]=[{"module":k,"research_datasets":dm[k],"provisional_research_trl":mp[k][0],"assessment":"internal provisional; not certified","basis":mp[k][1]} for k in mp]
 report["summary"]={"modules":9,"modules_with_research_evidence":9,"models_or_evidence_reports":len(report["models"]),"industrial_trl5_claimed":False}
 out=OUT/"research_maturity_report.json"; out.write_text(json.dumps(report,ensure_ascii=False,indent=2,default=lambda o: o.item() if hasattr(o,"item") else str(o)),encoding="utf-8")
 lines=["# CatalystMind — گزارش بلوغ پژوهشی","", "ارزیابی داخلی و موقت؛ بدون گواهی TRL 5.","","| ماژول | داده | ارزیابی موقت | مبنا |","|---|---|---:|---|"]
 for x in report["module_registry"]: lines.append("| "+x["module"]+" | "+", ".join(x["research_datasets"])+" | TRL "+str(x["provisional_research_trl"])+"* | "+x["basis"]+" |")
 lines += ["","*TRL موقت پژوهشی، نه گواهی رسمی یا تأیید محیط صنعتی.*","","## نتایج مدل‌ها"]
 for k,v in report["models"].items(): lines += ["","### "+k,"",json.dumps(v,ensure_ascii=False,indent=2,default=lambda o: o.item() if hasattr(o,"item") else str(o))]
 (OUT/"research_maturity_report.md").write_text("\n".join(lines),encoding="utf-8")
 print(json.dumps(report["summary"],ensure_ascii=False))
 for k,v in report["models"].items(): print(k,json.dumps(v,ensure_ascii=False,default=lambda o: o.item() if hasattr(o,"item") else str(o))[:1400])
 print("REPORT",out)
if __name__=="__main__": main()
