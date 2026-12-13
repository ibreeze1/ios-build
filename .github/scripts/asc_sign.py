#!/usr/bin/env python3
"""App Store Connect API ile geçici dağıtım sertifikası + App Store profili oluşturur / siler.

Kullanım:
  asc_sign.py create <csr.pem> <out_dir> <bundle_id> <profile_name>
      -> out_dir/cert.cer, out_dir/profile.mobileprovision, out_dir/state.json
  asc_sign.py cleanup <out_dir>
      -> state.json'daki sertifikayı iptal eder, profili siler

Ortam: ASC_KEY_ID, ASC_ISSUER_ID, ASC_KEY_PATH
Gizli değerler yazdırılmaz.
"""
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request

import jwt  # pyjwt[crypto]

API = "https://api.appstoreconnect.apple.com/v1"


def token():
    with open(os.environ["ASC_KEY_PATH"], "rb") as f:
        key = f.read()
    now = int(time.time())
    return jwt.encode(
        {"iss": os.environ["ASC_ISSUER_ID"], "iat": now, "exp": now + 900, "aud": "appstoreconnect-v1"},
        key,
        algorithm="ES256",
        headers={"kid": os.environ["ASC_KEY_ID"], "typ": "JWT"},
    )


def call(method, path, body=None):
    req = urllib.request.Request(API + path, method=method)
    req.add_header("Authorization", "Bearer " + token())
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, data) as r:
            raw = r.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")
        print(f"ASC API hatası {e.code} {method} {path.split('?')[0]}: {detail}", file=sys.stderr)
        raise SystemExit(1)


def create(csr_path, out_dir, bundle_id, profile_name):
    os.makedirs(out_dir, exist_ok=True)
    with open(csr_path) as f:
        csr = f.read()

    cert = call("POST", "/certificates", {"data": {"type": "certificates", "attributes": {
        "certificateType": "DISTRIBUTION", "csrContent": csr}}})["data"]
    cert_id = cert["id"]
    state = {"cert_id": cert_id}
    with open(os.path.join(out_dir, "state.json"), "w") as f:
        json.dump(state, f)
    with open(os.path.join(out_dir, "cert.cer"), "wb") as f:
        f.write(base64.b64decode(cert["attributes"]["certificateContent"]))
    print("Dağıtım sertifikası oluşturuldu.")

    found = call("GET", f"/bundleIds?filter[identifier]={bundle_id}&limit=200")["data"]
    found = [b for b in found if b["attributes"]["identifier"] == bundle_id]
    if found:
        bid = found[0]["id"]
        print("Bundle ID bulundu.")
    else:
        bid = call("POST", "/bundleIds", {"data": {"type": "bundleIds", "attributes": {
            "identifier": bundle_id, "name": "Ball Sort Realms", "platform": "IOS"}}})["data"]["id"]
        print("Bundle ID oluşturuldu.")

    prof = call("POST", "/profiles", {"data": {"type": "profiles",
        "attributes": {"name": profile_name, "profileType": "IOS_APP_STORE"},
        "relationships": {
            "bundleId": {"data": {"type": "bundleIds", "id": bid}},
            "certificates": {"data": [{"type": "certificates", "id": cert_id}]}}}})["data"]
    state["profile_id"] = prof["id"]
    with open(os.path.join(out_dir, "state.json"), "w") as f:
        json.dump(state, f)
    with open(os.path.join(out_dir, "profile.mobileprovision"), "wb") as f:
        f.write(base64.b64decode(prof["attributes"]["profileContent"]))
    print("App Store profili oluşturuldu.")


def cleanup(out_dir):
    p = os.path.join(out_dir, "state.json")
    if not os.path.exists(p):
        print("Temizlenecek bir şey yok.")
        return
    with open(p) as f:
        state = json.load(f)
    for key, path, msg in (("profile_id", "/profiles/", "Geçici profil silindi."),
                           ("cert_id", "/certificates/", "Geçici sertifika iptal edildi.")):
        if state.get(key):
            try:
                call("DELETE", path + state[key])
                print(msg)
            except SystemExit:
                print(f"Uyarı: {key} silinemedi, App Store Connect'ten elle silinebilir.")


if __name__ == "__main__":
    if sys.argv[1] == "create":
        create(*sys.argv[2:6])
    elif sys.argv[1] == "cleanup":
        cleanup(sys.argv[2])
    else:
        raise SystemExit("bilinmeyen komut")
