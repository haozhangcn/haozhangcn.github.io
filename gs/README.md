# Citation updater

The Citation workflow reads the public Scholar profile identified by the
`GOOGLE_SCHOLAR_ID` Actions secret. Only successful runs on `main` publish
`gs.json`, `citation.json`, `h.json`, and `pubs/*.json` to the `gs` branch.
If fetching or validation fails, the existing data and timestamp stay intact.

## Connections

The updater tries a direct connection, a free proxy, then a fresh direct
connection. Each attempt has a 120-second timeout. Both scholarly sessions
use the selected connection so that direct requests do not depend on proxy
discovery.

If you already use a Scholar-compatible proxy, you can set the optional
`GOOGLE_SCHOLAR_PROXY` Actions secret to its full URL. The updater then tries
that proxy first, followed by direct access and a free proxy. Keep credentials
in GitHub Secrets.

[free-proxy issue 66](https://github.com/jundymek/free-proxy/issues/66)
tracks two columns removed from the proxy list. During discovery, the updater
allows the missing country code and HTTPS columns because scholarly uses
neither filter. It still checks the address, protocol, and anonymity columns.
Revisit this workaround when updating the pinned free-proxy version.

## Testing

From the repository root, install the dependencies and run the offline tests.

```sh
python -m pip install -r gs/requirements.txt
python -m unittest discover -s gs -v
```

For a live fetch without publishing, select a non-main branch in
**Actions → Citation → Run workflow**. Check the **Fetch Google Scholar data**
step to confirm the connection succeeded. Pull request tests use fixtures.
