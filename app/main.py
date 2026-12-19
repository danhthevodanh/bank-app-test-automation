"""Demo bank web app (the system under test).

A deliberately small banking app with a session-cookie login, a few HTML screens
and a matching JSON API, so the Playwright UI tests and the httpx API tests hit
the same behaviour. It is NOT a real bank — see app/store.py for the three bugs
seeded on purpose.

Run:  uvicorn app.main:app --port 8000
"""
from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from .store import BankError, store

app = FastAPI(title="Demo Bank")
templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))

COOKIE = "session"


def dollars_to_cents(value) -> int:
    return int(round(float(value) * 100))


def cents(a: int) -> str:
    return f"{a / 100:,.2f}"


def token_of(request: Request) -> str | None:
    return request.cookies.get(COOKIE)


def render(request: Request, template: str, status_code: int = 200, **ctx) -> HTMLResponse:
    ctx["cents"] = cents
    return templates.TemplateResponse(request, template, ctx, status_code=status_code)


# ---------------------------------------------------------------------------
# JSON API
# ---------------------------------------------------------------------------
@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/_test/reset")
def reset():
    """Re-seed the store to a known state. Used by tests for isolation."""
    store.seed()
    return {"status": "reset"}


def _acc_json(a):
    return {"account_id": a.account_id, "type": a.acc_type, "balance": a.balance_cents / 100}


@app.post("/api/login")
async def api_login(request: Request):
    body = await request.json()
    try:
        token = store.login(body.get("username", ""), body.get("password", ""))
    except BankError as e:
        return JSONResponse({"error": e.message}, status_code=e.status)
    cid = store.sessions[token]
    resp = JSONResponse({"token": token, "customer_id": cid})
    resp.set_cookie(COOKIE, token, httponly=True)
    return resp


@app.post("/api/logout")
def api_logout(request: Request):
    store.logout(token_of(request))
    return {"status": "logged_out"}


def _require(request: Request) -> str:
    return store.customer_for(token_of(request))


@app.get("/api/accounts")
def api_accounts(request: Request):
    try:
        cid = _require(request)
    except BankError as e:
        return JSONResponse({"error": e.message}, status_code=e.status)
    return [_acc_json(a) for a in store.accounts_for(cid)]


@app.get("/api/accounts/{account_id}")
def api_account(account_id: int, request: Request):
    try:
        cid = _require(request)
        acc = store.get_account(cid, account_id)
    except BankError as e:
        return JSONResponse({"error": e.message}, status_code=e.status)
    return _acc_json(acc)


@app.post("/api/accounts")
async def api_open(request: Request):
    body = await request.json()
    try:
        cid = _require(request)
        acc = store.open_account(cid, body.get("type", ""), dollars_to_cents(body.get("initial_balance", 0)))
    except BankError as e:
        return JSONResponse({"error": e.message}, status_code=e.status)
    return JSONResponse(_acc_json(acc), status_code=201)


@app.post("/api/transfer")
async def api_transfer(request: Request):
    body = await request.json()
    try:
        cid = _require(request)
        store.transfer(cid, int(body["from_account"]), int(body["to_account"]),
                       dollars_to_cents(body["amount"]))
    except BankError as e:
        return JSONResponse({"error": e.message}, status_code=e.status)
    return {"status": "ok"}


@app.post("/api/billpay")
async def api_billpay(request: Request):
    body = await request.json()
    try:
        cid = _require(request)
        store.bill_pay(cid, int(body["from_account"]), body.get("payee", ""),
                       dollars_to_cents(body["amount"]))
    except BankError as e:
        return JSONResponse({"error": e.message}, status_code=e.status)
    return {"status": "ok"}


@app.get("/api/transactions")
def api_txns(request: Request):
    try:
        cid = _require(request)
    except BankError as e:
        return JSONResponse({"error": e.message}, status_code=e.status)
    return [
        {"txn_id": t.txn_id, "account_id": t.account_id, "kind": t.kind,
         "amount": t.amount_cents / 100, "description": t.description, "date": t.on_date}
        for t in store.txns_for(cid)
    ]


# ---------------------------------------------------------------------------
# HTML UI
# ---------------------------------------------------------------------------
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    if store.sessions.get(token_of(request) or ""):
        return RedirectResponse("/overview", status_code=303)
    return RedirectResponse("/login", status_code=303)


@app.get("/login", response_class=HTMLResponse)
def login_form(request: Request):
    return render(request, "login.html", error=None)


@app.post("/login", response_class=HTMLResponse)
def login_submit(request: Request, username: str = Form(""), password: str = Form("")):
    try:
        token = store.login(username, password)
    except BankError as e:
        return render(request, "login.html", status_code=401, error=e.message)
    resp = RedirectResponse("/overview", status_code=303)
    resp.set_cookie(COOKIE, token, httponly=True)
    return resp


@app.get("/logout")
def logout(request: Request):
    store.logout(token_of(request))
    resp = RedirectResponse("/login", status_code=303)
    resp.delete_cookie(COOKIE)
    return resp


def _guard(request: Request):
    try:
        return _require(request), None
    except BankError:
        return None, RedirectResponse("/login", status_code=303)


@app.get("/overview", response_class=HTMLResponse)
def overview(request: Request):
    cid, redirect = _guard(request)
    if redirect:
        return redirect
    accs = store.accounts_for(cid)
    name = next(u["name"] for u in store.users.values() if u["customer_id"] == cid)
    return render(request, "overview.html", accounts=accs, name=name)


@app.get("/transfer", response_class=HTMLResponse)
def transfer_form(request: Request):
    cid, redirect = _guard(request)
    if redirect:
        return redirect
    return render(request, "transfer.html", accounts=store.accounts_for(cid), error=None, done=False)


@app.post("/transfer", response_class=HTMLResponse)
def transfer_submit(request: Request, from_account: str = Form(""),
                    to_account: str = Form(""), amount: str = Form("")):
    cid, redirect = _guard(request)
    if redirect:
        return redirect
    error, done = None, False
    try:
        store.transfer(cid, int(from_account), int(to_account), dollars_to_cents(amount))
        done = True
    except (BankError, ValueError) as e:
        error = getattr(e, "message", "Invalid input")
    return render(request, "transfer.html", accounts=store.accounts_for(cid), error=error, done=done)


@app.get("/open-account", response_class=HTMLResponse)
def open_form(request: Request):
    cid, redirect = _guard(request)
    if redirect:
        return redirect
    return render(request, "open_account.html", error=None, opened=None)


@app.post("/open-account", response_class=HTMLResponse)
def open_submit(request: Request, acc_type: str = Form("CHECKING"), initial_balance: str = Form("0")):
    cid, redirect = _guard(request)
    if redirect:
        return redirect
    error, opened = None, None
    try:
        acc = store.open_account(cid, acc_type, dollars_to_cents(initial_balance))
        opened = acc.account_id
    except (BankError, ValueError) as e:
        error = getattr(e, "message", "Invalid input")
    return render(request, "open_account.html", error=error, opened=opened)


@app.get("/billpay", response_class=HTMLResponse)
def billpay_form(request: Request):
    cid, redirect = _guard(request)
    if redirect:
        return redirect
    return render(request, "billpay.html", accounts=store.accounts_for(cid), error=None, done=False)


@app.post("/billpay", response_class=HTMLResponse)
def billpay_submit(request: Request, from_account: str = Form(""),
                   payee: str = Form(""), amount: str = Form("")):
    cid, redirect = _guard(request)
    if redirect:
        return redirect
    error, done = None, False
    try:
        store.bill_pay(cid, int(from_account), payee, dollars_to_cents(amount))
        done = True
    except (BankError, ValueError) as e:
        error = getattr(e, "message", "Invalid input")
    return render(request, "billpay.html", accounts=store.accounts_for(cid), error=error, done=done)
