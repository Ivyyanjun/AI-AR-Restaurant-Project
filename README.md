# AI-AR-Restaurant-Project
Establish the feasibility of implementing a conversational Al system for restaurant customer interaction by designing, developing, and testing basic features.

## Backend JSON Export Service (for Unity)

This repo now includes a lightweight FastAPI backend that can export your database as JSON for consumption by a Unity frontend.

### Quickstart

1. Create and activate a virtual environment, then install deps:

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Configure the database connection in `.env` (SQLite default is provided):

```
cp .env.example .env
# edit DB_URL if needed (Postgres/MySQL/SQLite supported)
```

3. Run the server:

```
source .venv/bin/activate
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

### Endpoints

- `GET /health` – health check
- `GET /export` – returns a JSON object of all tables
  - Query params: `limit` (int), `schema` (str)
- `GET /export/{tableName}` – returns an array of row objects for one table
  - Query params: `limit` (int), `schema` (str)

### CLI Export

```
source .venv/bin/activate
python -m backend.app.cli all --out /workspace/backend/data/export_all.json
python -m backend.app.cli table MenuItems --out /workspace/backend/data/menu.json
```

### Unity Fetch Example (C#)

```csharp
using System.Collections;
using UnityEngine;
using UnityEngine.Networking;

public class DataFetcher : MonoBehaviour {
    IEnumerator Start() {
        using (UnityWebRequest req = UnityWebRequest.Get("http://localhost:8000/export")) {
            req.SetRequestHeader("Accept", "application/json");
            yield return req.SendWebRequest();

            if (req.result != UnityWebRequest.Result.Success) {
                Debug.LogError($"Error: {req.error}");
            } else {
                string json = req.downloadHandler.text;
                Debug.Log(json);
                // Deserialize into your data models
            }
        }
    }
}
```

If your Unity editor runs on a device/emulator, replace `localhost` with your machine IP.

