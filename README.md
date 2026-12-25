# IPO Analyzer

A Streamlit dashboard for Indian Mainboard IPOs. It uses IPO Guru's documented API when a key is configured and shows clearly labelled fictional sample data otherwise.

## Run locally

Install dependencies from `requirements.txt`, then run `streamlit run app.py`.

For live data, create `.streamlit/secrets.toml` containing:

```toml
IPOGURU_API_KEY = "your-key"
```

The secrets file is excluded from Git. In Streamlit Community Cloud, add the same entry under the app's Secrets settings.

## Data and refresh

The dashboard requests the Mainboard IPO list on the first app visit after 10:00 AM and 2:00 PM IST. Subsequent visits in that time window use Streamlit's in-memory cache. If the request fails, the last saved response is used when available. Streamlit Community Cloud may restart the app, so its local cache is not guaranteed to survive a restart. The free API plan provides total subscription but QIB, NII and Retail subscription require a higher IPO Guru plan.

IPO data by [IPO Guru](https://www.ipoguru.in/). Figures are for research and should be verified before an investment decision.
