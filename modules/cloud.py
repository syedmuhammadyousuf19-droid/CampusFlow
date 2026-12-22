"""Use Supabase Auth and PostgREST with the signed-in user's RLS permissions."""

import time
import requests

from modules.state import Campus


class Store:
    def __init__(self, url, key):
        self.url = url.rstrip("/")
        if not self.url.startswith("https://") or not key.startswith("sb_publishable_"):
            raise ValueError("Check the HTTPS Supabase URL and publishable key.")
        self.key = key
        self.token = None

    def request(self, method, path, body=None):
        headers = {"apikey": self.key, "Prefer": "return=representation"}
        if self.token:
            headers["Authorization"] = "Bearer " + self.token
        try:
            r = requests.request(
                method,
                self.url + path,
                json=body,
                headers=headers,
                timeout=10,
                allow_redirects=False,
            )
            r.raise_for_status()
            return r.json()
        except (requests.RequestException, ValueError):
            raise ValueError(
                "Cloud request failed. Check sign-in and connection, then reload cloud data before retrying."
            ) from None

    def authenticate(self, grant, fields):
        data = self.request("POST", "/auth/v1/token?grant_type=" + grant, fields)
        role = data["user"]["app_metadata"].get("campus_role")
        if role not in ("admin", "viewer"):
            raise ValueError("No CampusFlow role assigned.")
        self.role = role
        self.token = data["access_token"]
        self.refresh = data["refresh_token"]
        self.expiry = time.time() + data["expires_in"] - 60

    def sync(self, records=None):
        if time.time() >= self.expiry:
            self.authenticate("refresh_token", {"refresh_token": self.refresh})
        path = "/rest/v1/campusflow?id=eq.1"
        if records is None:
            rows = self.request("GET", path)
        else:
            if self.role != "admin":
                raise ValueError("Teacher view is read-only.")
            rows = self.request(
                "PATCH",
                path + f"&revision=eq.{self.revision}",
                dict(records=records, revision=self.revision + 1),
            )
        if len(rows) != 1:
            raise ValueError(
                "Cloud records changed or access was denied. Reload cloud data before editing."
            )
        self.revision = rows[0]["revision"]
        return rows[0]["records"]


def connect(store):
    db = Campus()
    records = store.sync()
    if records is None:
        if store.role != "admin":
            raise ValueError("An administrator must initialize the campus first.")
        store.sync(db.snapshot())
    else:
        db.load(records)
    db.store = store
    return db
