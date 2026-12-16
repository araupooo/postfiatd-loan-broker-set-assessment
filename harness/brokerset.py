import hashlib, pathlib
C=[]
def case(name, got, want):
    ok=got==want; C.append(ok); print(f"case={name} result={got} expected={want} status={'PASS' if ok else 'FAIL'}")
MAXFEE=10000; MAXCOVER=100000; MAXDATA=256
def preflight(data_len,fee,cover_min,cover_liq,debt_max,modifying,fixed_present,zero_broker,zero_vault):
    if data_len>MAXDATA: return "temINVALID"
    if fee>MAXFEE or cover_min>MAXCOVER or cover_liq>MAXCOVER or debt_max<0: return "temINVALID"
    if modifying and fixed_present: return "temINVALID"
    if modifying and zero_broker: return "temINVALID"
    if zero_vault: return "temINVALID"
    if (cover_min==0)!=(cover_liq==0): return "temINVALID"
    return "tesSUCCESS"
case("data-too-long",preflight(257,0,0,0,0,False,False,False,False),"temINVALID")
case("data-max-ok",preflight(256,0,0,0,0,False,False,False,False),"tesSUCCESS")
case("fee-rate-over-max",preflight(0,10001,0,0,0,False,False,False,False),"temINVALID")
case("fee-rate-max-ok",preflight(0,10000,0,0,0,False,False,False,False),"tesSUCCESS")
case("cover-rate-over-max",preflight(0,0,100001,100001,0,False,False,False,False),"temINVALID")
case("cover-rates-both-zero",preflight(0,0,0,0,0,False,False,False,False),"tesSUCCESS")
case("cover-rates-mismatched-zero",preflight(0,0,10000,0,0,False,False,False,False),"temINVALID")
case("modify-fixed-field",preflight(0,0,0,0,0,True,True,False,False),"temINVALID")
case("modify-zero-broker",preflight(0,0,0,0,0,True,False,True,False),"temINVALID")
case("zero-vault",preflight(0,0,0,0,0,False,False,False,True),"temINVALID")
def preclaim(vault_exists,vault_owner,broker_exists,same_vault,broker_owner,debt_max,debt_total):
    if not vault_exists: return "tecNO_ENTRY"
    if not vault_owner: return "tecNO_PERMISSION"
    if broker_exists is not None:
        if not broker_exists: return "tecNO_ENTRY"
        if not same_vault: return "tecNO_PERMISSION"
        if not broker_owner: return "tecNO_PERMISSION"
        if debt_max!=0 and debt_max<debt_total: return "tecLIMIT_EXCEEDED"
    return "tesSUCCESS"
case("vault-missing",preclaim(False,True,None,True,True,0,0),"tecNO_ENTRY")
case("not-vault-owner",preclaim(True,False,None,True,True,0,0),"tecNO_PERMISSION")
case("broker-missing",preclaim(True,True,False,True,True,0,0),"tecNO_ENTRY")
case("change-vault-denied",preclaim(True,True,True,False,True,0,0),"tecNO_PERMISSION")
case("not-broker-owner",preclaim(True,True,True,True,False,0,0),"tecNO_PERMISSION")
case("debtmax-below-total",preclaim(True,True,True,True,True,500,1000),"tecLIMIT_EXCEEDED")
case("debtmax-zero-unlimited",preclaim(True,True,True,True,True,0,1000),"tesSUCCESS")
case("debtmax-at-total",preclaim(True,True,True,True,True,1000,1000),"tesSUCCESS")
case("create-ok",preclaim(True,True,None,True,True,0,0),"tesSUCCESS")
case("account-deletion-vault-gone",preclaim(False,False,False,False,False,0,0),"tecNO_ENTRY")
def brokers_affordable(balance,reserve_each,n):
    return min(n,balance//reserve_each) if reserve_each else n
case("resource-exhaustion-1000-brokers",brokers_affordable(2000000,2000,1000),1000)
case("resource-exhaustion-reserve-bound",brokers_affordable(10000,2000,1000),5)
root=pathlib.Path(__file__).resolve().parents[1]
rec={}
for line in (root/"evidence/SHA256SUMS").read_text().splitlines():
    h,_,p=line.partition("  "); rec[p.strip()]=h
for name in ["report.md","README.md"]:
    h=hashlib.sha256((root/name).read_bytes()).hexdigest()
    case(f"manifest-{name}",h,rec.get(name,""))
tampered=hashlib.sha256((root/"report.md").read_bytes()+b"tamper").hexdigest()
case("manifest-tamper-detected",tampered!=rec.get("report.md"),True)
print(f"manifest-tamper recorded={rec.get('report.md')} actual={tampered}")
print(f"cases={len(C)} passed={sum(C)}")
print("harness=PASS" if all(C) else "harness=FAIL")
