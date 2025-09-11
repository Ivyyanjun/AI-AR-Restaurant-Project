# AI-AR-Restaurant-Project
Establish the feasibility of implementing a conversational Al system for restaurant customer interaction by designing, developing, and testing basic features.

## Backend JSON Export API

This repo now includes a minimal FastAPI service that exposes a JSON export endpoint suitable for Unity. It supports Postgres and MongoDB sources, with a safe in-memory fallback when no DB is configured.

### Endpoints

- `GET /healthz` — health check
- `GET /export?limit=NNN` — returns JSON objects from the configured DB, or fallback sample data

### Quickstart

1. Python 3.11+ recommended.
2. Create and activate a virtual environment.
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Copy `.env.example` to `.env` and set configuration. For fallback mode, leave `DB_TYPE` empty.

5. Run the API:

   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

6. Test it:

   ```bash
   curl http://localhost:8000/export | jq
   ```

### Configuration (.env)

See `.env.example` for all options. Key variables:

- `DB_TYPE=postgres|mongo` — choose a source, or leave blank for fallback
- Postgres: `POSTGRES_DSN`, and either `POSTGRES_QUERY` or `POSTGRES_TABLE`
- Mongo: `MONGO_URI`, `MONGO_DB`, `MONGO_COLLECTION`, optional `MONGO_FILTER_JSON`
- `EXPORT_LIMIT` — default max rows/documents (overridable via `?limit=`)

### Unity integration

Below is a simple Unity C# example using `UnityWebRequest` to fetch JSON from `/export`.

```csharp
using System.Collections;
using UnityEngine;
using UnityEngine.Networking;

public class ExportFetcher : MonoBehaviour
{
    [SerializeField] private string baseUrl = "http://localhost:8000";
    [SerializeField] private int limit = 100;

    void Start()
    {
        StartCoroutine(FetchExport());
    }

    IEnumerator FetchExport()
    {
        string url = string.Format("{0}/export?limit={1}", baseUrl, limit);
        using (UnityWebRequest req = UnityWebRequest.Get(url))
        {
            req.SetRequestHeader("Accept", "application/json");
            yield return req.SendWebRequest();

            if (req.result != UnityWebRequest.Result.Success)
            {
                Debug.LogError("Export request failed: " + req.error);
            }
            else
            {
                // Response shape: { source, exported_at, count, data: [ ... ] }
                string json = req.downloadHandler.text;
                Debug.Log("Export JSON: " + json);

                // Optionally parse into a data model:
                // var payload = JsonUtility.FromJson<ExportPayload>(json);
            }
        }
    }
}
```

If you need CORS restrictions, update `allow_origins` in `app/main.py`.

### Notes

- Postgres connector uses `psycopg2-binary`; provide a DSN and either a query or a table name.
- Mongo connector uses `motor`; provide URI, DB, and collection; `_id` is stringified.
- Fallback returns a small dataset suitable for testing.
