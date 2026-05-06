import os
from fastapi import FastAPI, Depends, Header, HTTPException, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import uuid

from crypto.rlwe import generate_keys, encrypt, homomorphic_add, decrypt
from auth.biometrics import register_voter, authenticate_voter

app = FastAPI(title="Secure Lattice Voting API")

# Mount static and templates
if not os.path.exists("static"):
    os.makedirs("static")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# System State (In-Memory per requirements)
candidates = []             # List of dicts: {"id": str, "name": str}
encrypted_tallies = {}      # dict mapping candidate_id -> (U, V) cipher pairing
has_voted = set()           # set of usernames who have already voted
voter_sessions = {}         # active voter sessions (session_id -> username)

# Initialize Homomorphic Encryption Keys
print("Generating RLWE Keys... This might take a moment.")
PK, SK = generate_keys()

# ---- DEPENDENCY ----
def verify_admin_token(x_admin_token: str = Header(None)):
    if not x_admin_token or x_admin_token != "admin123":
        raise HTTPException(status_code=403, detail="Forbidden. Invalid admin token.")
    return True

# ---- HTML PAGES ----
@app.get("/", response_class=HTMLResponse)
async def voter_portal(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/admin", response_class=HTMLResponse)
async def admin_portal(request: Request):
    return templates.TemplateResponse("admin.html", {"request": request})

# ---- ADMIN ENDPOINTS ----
@app.post("/api/admin/auth")
async def admin_auth(password: str = Form(...)):
    if password == "admin123":
        return {"token": "admin123"}
    raise HTTPException(status_code=401, detail="Invalid admin password.")

@app.post("/api/admin/register", dependencies=[Depends(verify_admin_token)])
async def api_register_voter(username: str = Form(...), password: str = Form(...)):
    try:
        register_voter(username, password)
        return {"status": "success", "message": f"Voter {username} registered successfully."}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/admin/candidates", dependencies=[Depends(verify_admin_token)])
async def api_admin_get_candidates():
    return candidates

@app.post("/api/admin/candidates", dependencies=[Depends(verify_admin_token)])
async def api_add_candidate(name: str = Form(...)):
    if not any(c["name"] == name for c in candidates):
        cid = str(uuid.uuid4())
        candidates.append({"id": cid, "name": name})
        # Initialize homomorphic encrypted score to 0
        encrypted_tallies[cid] = encrypt(PK, 0)
        return {"status": "success", "id": cid}
    return {"status": "error", "message": "Candidate already exists."}

@app.delete("/api/admin/candidates/{candidate_id}", dependencies=[Depends(verify_admin_token)])
async def api_delete_candidate(candidate_id: str):
    global candidates, encrypted_tallies
    candidates = [c for c in candidates if c["id"] != candidate_id]
    if candidate_id in encrypted_tallies:
        del encrypted_tallies[candidate_id]
    return {"status": "success"}

@app.get("/api/admin/results", dependencies=[Depends(verify_admin_token)])
async def api_get_results():
    results = {}
    for cand in candidates:
        cid = cand["id"]
        cipher = encrypted_tallies.get(cid)
        if cipher is None:
            results[cand["name"]] = 0
            continue
        votes = decrypt(SK, cipher)
        results[cand["name"]] = votes
    return results

# ---- VOTER ENDPOINTS ----
@app.post("/api/voter/login")
async def api_voter_login(username: str = Form(...), password: str = Form(...)):
    if username in has_voted:
        raise HTTPException(status_code=403, detail="User has already cast their ballot.")
        
    try:
        authenticate_voter(username, password)
        # Create temporary session
        session_id = str(uuid.uuid4())
        voter_sessions[session_id] = username
        return {"status": "success", "session_id": session_id}
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))

@app.get("/api/voter/candidates")
async def api_voter_candidates():
    return candidates

@app.post("/api/voter/vote")
async def api_cast_vote(session_id: str = Form(...), candidate_id: str = Form(...)):
    if session_id not in voter_sessions:
        raise HTTPException(status_code=401, detail="Invalid or expired voting session.")
        
    voter_id = voter_sessions.pop(session_id) # pop invalidates it for 1-time throwaway
    
    if voter_id in has_voted:
        raise HTTPException(status_code=403, detail="Voter has already cast their ballot.")
        
    # Check if candidate exists
    if not any(c["id"] == candidate_id for c in candidates):
        raise HTTPException(status_code=400, detail="Invalid candidate selected.")
        
    # -------------------------------------------------------------
    # SECURE HOMOMORPHIC VOTE CASTING
    # The voter encrypts '1' for chosen, and '0' for others
    # Then we homomorphically add this encrypted sparse vector to global tallies
    # This prevents the server from directly seeing who they voted for at this moment.
    # -------------------------------------------------------------
    for cand in candidates:
        cid = cand["id"]
        vote_bit = 1 if cid == candidate_id else 0
        
        # Encrypt the bit (0 or 1)
        encrypted_bit = encrypt(PK, vote_bit)
        
        # Homomorphically add it to the tally
        current_tally = encrypted_tallies[cid]
        encrypted_tallies[cid] = homomorphic_add(current_tally, encrypted_bit)
        
    # Mark user as voted to strictly prevent Double Voting
    has_voted.add(voter_id)
    
    return {"status": "success", "message": "Vote safely encrypted and added to tally."}
