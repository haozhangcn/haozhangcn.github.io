# Citation updater

The Citation workflow reads the public Scholar profile identified by the
`GOOGLE_SCHOLAR_ID` Actions secret. Only successful runs on `main` publish
`gs.json`, `citation.json`, `h.json`, and `pubs/*.json` to the `gs` branch.
If fetching or validation fails, the existing data and timestamp stay intact.

## Connections

The updater tries a direct connection, a free proxy, then a fresh direct
connection. Direct attempts have a 45-second timeout. Proxy attempts have
a 120-second limit including discovery and retries. Both scholarly sessions
use the selected connection so that direct requests do not depend on proxy
discovery.

If you already use a Scholar-compatible proxy, you can set the optional
`GOOGLE_SCHOLAR_PROXY` Actions secret to its full URL. The updater then tries
that proxy first, followed by direct access and a free proxy. Keep credentials
in GitHub Secrets.

The free-proxy fallback looks up the address and protocol by column name.
The provider [removed two other columns](https://github.com/jundymek/free-proxy/issues/66)
and started marking HTTP proxies that support HTTPS as `HTTPS`. The adapter
for free-proxy 1.3.1 accepts either label and checks for a public IPv4 address
and valid port before trying up to three candidates. Scholar requests still
use HTTPS with certificate verification.

## Testing

From the repository root, install the dependencies and run the offline tests.

```sh
python -m pip install -r gs/requirements.txt
python -m unittest discover -s gs -v
```

For a live fetch without publishing, select a non-main branch in
**Actions → Citation → Run workflow**. Check the **Fetch Google Scholar data**
step to confirm the connection succeeded. A separate check on these manual
branch runs verifies that the live proxy list still parses, even if the direct
connection succeeds. Pull request tests use fixtures.
