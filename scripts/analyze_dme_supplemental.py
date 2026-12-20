"""Audit supplementary TU Berlin Berty-type experimental sweeps and equilibrium references."""
import json, hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/"data"/"real"/"sources"
OUT=ROOT/"data"/"real"/"derived"
OUT.mkdir(parents=True,exist_ok=True)
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1<<20),b""): h.update(b)
 return h.hexdigest()
def describe(df,cols):
 return {c:{"min":float(df[c].min()),"max":float(df[c].max()),"mean":float(df[c].mean())} for c in cols if c in df and pd.api.types.is_numeric_dtype(df[c])}
def equilibrium_check(df,curve,temp_col,target_col,eq_col):
 eq=curve.sort_values("T_C_equilibrium")
 pred=np.interp(df[temp_col],eq["T_C_equilibrium"],eq[eq_col])
 diff=df[target_col].to_numpy()-pred
 return {"n":int(len(df)),"exceed_count":int((diff>1e-8).sum()),"max_observed_minus_equilibrium_pct":float(diff.max()),"mean_equilibrium_margin_pct":float((-diff).mean())}
def main():
 meth=pd.read_csv(SRC/"methanol_synthesis_extended_T.csv")
 dme=pd.read_csv(SRC/"dme_synthesis_extended_T.csv")
 cfg=pd.read_csv(SRC/"tandem_catalyst_configuration_comparison.csv")
 speed=pd.read_csv(SRC/"tandem_stirrer_speed_effect.csv")
 meq=pd.read_csv(SRC/"methanol_synthesis_equilibrium_reference.csv")
 deq=pd.read_csv(SRC/"dme_synthesis_equilibrium_reference.csv")
 teq=pd.read_csv(SRC/"tandem_equilibrium_reference.csv")
 spearman={}
 for c in ["X_CO2_pct","Y_DME_pct","S_DME_pct"]:
  spearman[c]={"rho":float(spearmanr(speed["Stirrer_Speed_RPM"],speed[c]).statistic),"pvalue":float(spearmanr(speed["Stirrer_Speed_RPM"],speed[c]).pvalue)}
 result={
  "source_doi":"10.14279/depositonce-26843",
  "license":"CC BY 4.0",
  "main_campaign_rows":181,
  "supplementary_experimental_rows":int(len(meth)+len(dme)+len(cfg)+len(speed)),
  "total_experimental_rows":int(181+len(meth)+len(dme)+len(cfg)+len(speed)),
  "equilibrium_reference_points":int(len(meq)+len(deq)+len(teq)),
  "sweeps":{
   "methanol_extended_temperature":{"rows":len(meth),"metrics":describe(meth,["T_C","X_CO2_pct","Y_MeOH_pct","S_MeOH_pct"]),"equilibrium_check":equilibrium_check(meth,meq,"T_C","X_CO2_pct","X_CO2_equilibrium_pct")},
   "dme_extended_temperature":{"rows":len(dme),"metrics":describe(dme,["T_C","X_MeOH_pct","S_DME_pct","Y_DME_pct"]),"equilibrium_check":equilibrium_check(dme,deq,"T_C","X_MeOH_pct","X_MeOH_equilibrium_pct")},
   "tandem_configuration":{"rows":len(cfg),"metrics":describe(cfg,["T_C","X_CO2_pct","Y_DME_pct","S_DME_pct"]),"by_configuration":{str(k):{c:float(v) for c,v in row.items()} for k,row in cfg.groupby("Catalyst_Configuration")[["X_CO2_pct","Y_DME_pct","S_DME_pct"]].mean().round(4).to_dict("index").items()},"equilibrium_check":equilibrium_check(cfg,teq,"T_C","X_CO2_pct","X_CO2_equilibrium_pct")},
   "tandem_stirrer_speed":{"rows":len(speed),"metrics":describe(speed,["Stirrer_Speed_RPM","X_CO2_pct","Y_DME_pct","S_DME_pct"]),"spearman_vs_speed":spearman,"by_speed":{str(k):{c:float(v) for c,v in row.items()} for k,row in speed.groupby("Stirrer_Speed_RPM")[["X_CO2_pct","Y_DME_pct","S_DME_pct"]].mean().round(4).to_dict("index").items()}},
  },
  "equilibrium_points":{"methanol":len(meq),"dme":len(deq),"tandem":len(teq)},
  "training_policy":"supplementary sweeps and equilibrium references are kept outside the 181-row main-campaign model training; used for sensitivity and thermodynamic consistency checks only",
  "files":{}
 }
 files=["methanol_synthesis_extended_T.csv","dme_synthesis_extended_T.csv","tandem_catalyst_configuration_comparison.csv","tandem_stirrer_speed_effect.csv","methanol_synthesis_equilibrium_reference.csv","dme_synthesis_equilibrium_reference.csv","tandem_equilibrium_reference.csv","Experimental_Data_Kinetic_Studies.xlsx"]
 for f in files: result["files"][f]={"bytes":(SRC/f).stat().st_size,"sha256":sha(SRC/f)}
 p=OUT/"dme_supplemental_audit.json"
 p.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
 md=["# DME/Berty-type supplemental audit","",f"Main campaign: 181 rows; supplementary experiments: {result['supplementary_experimental_rows']}; total experiments: {result['total_experimental_rows']}; equilibrium reference points: {result['equilibrium_reference_points']}.","","Supplementary sweeps were not mixed into model training; they are reserved for sensitivity and thermodynamic consistency checks."]
 for k,v in result["sweeps"].items(): md += ["","## "+k,"",json.dumps(v,ensure_ascii=False,indent=2)]
 (OUT/"dme_supplemental_audit.md").write_text("\n".join(md),encoding="utf-8")
 print(json.dumps({"main":181,"supplementary":result["supplementary_experimental_rows"],"total":result["total_experimental_rows"],"equilibrium":result["equilibrium_reference_points"],"checks":{k:v.get("equilibrium_check") for k,v in result["sweeps"].items() if "equilibrium_check" in v}},ensure_ascii=False))
if __name__=="__main__": main()
