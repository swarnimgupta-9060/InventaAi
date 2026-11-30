# InventraAI — Smarter Selling, Powered by Data & AI

InventraAI is a Streamlit dashboard for electronics-retail sales analytics and product recommendations. It combines interactive business charts with optional local AI recommendations through Ollama (Llama 3).

## Features

- Revenue, profit, profit-margin, product, category and regional KPIs
- Product performance and sales/profit comparisons
- Monthly, quarterly, yearly and weekday trend analysis
- AI product recommendations using a local Ollama model
- Catalog gap analysis to suggest complementary products
- CSV export of AI recommendations

## Project structure

```text
VendorIQ/
├── app.py
├── analysis.py
├── data_loader.py
├── Recommendation.py
├── ollama_engine.py
├── requirements.txt
├── README.md
├── .gitignore
└── data/
    ├── README.md
    └── ecommerce_sales_data.csv
```

## Requirements

- Python 3.9 or newer
- pip
- The included CSV dataset (subject to its redistribution license)
- Ollama and the `llama3` model (only for AI recommendation features)

## Setup

### 1. Download the repository

```bash
git clone https://github.com/swarnimgupta-9060/InventaAi.git
cd VendorIQ
```

Or download the repository ZIP from GitHub and extract it.

### 2. Create and activate a virtual environment

**macOS / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install Python dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Check the dataset

The project expects the CSV at:

`data/ecommerce_sales_data.csv`

The supplied dataset has 3,500 rows and these columns:

- `Order Date`
- `Product Name` (the loader also accepts `Product`)
- `Category`
- `Region`
- `Quantity`
- `Sales`
- `Profit`

The loader uses the project folder as its base directory, not a hardcoded path on the developer's computer. It validates the file and required columns and displays a helpful error if something is missing.

### 5. (Optional) Set up local AI recommendations

Install Ollama from https://ollama.com, then run:

```bash
ollama pull llama3
ollama serve
```

Keep Ollama running in a separate terminal. The sales dashboard works without Ollama; only the AI recommendation features require it.

### 6. Run VendorIQ

```bash
streamlit run app.py
```

## Troubleshooting

- **Dataset not found:** Confirm the file is at `data/ecommerce_sales_data.csv`.
- **Missing columns:** Check the seven required column names listed above.
- **AI engine offline:** Start Ollama with `ollama serve` and confirm `llama3` is installed.
- **Dependency errors:** Activate the virtual environment and run `pip install -r requirements.txt`.

## Dataset license and redistribution

The CSV is included in this project package so the dashboard can be tested immediately. Before committing it to a public GitHub repository, verify the original source and license/terms explicitly permit redistribution. A dataset being publicly accessible does not automatically grant permission to republish it. If redistribution is not permitted, remove `data/ecommerce_sales_data.csv` from the public repository and provide users with instructions to obtain it from the original source.

Do not publish personal, customer-identifiable, confidential, or otherwise restricted data.

## Security and privacy

- Do not commit `.env` files, passwords, API keys, tokens, or Streamlit secrets.
- `.gitignore` excludes common local environment and secret files.
- The Ollama integration communicates with the Ollama service running locally at `localhost`; it does not require a cloud API key.
- Review datasets and generated recommendations before publishing or relying on them.

## Tech stack

Python · Streamlit · Pandas · Plotly · Requests · Ollama · Llama 3

## Notes and limitations

- Dashboard analytics depend on the supplied CSV matching the expected schema.
- LLM-generated recommendations and estimated prices are suggestions, not verified market data.
- AI recommendations require a local Ollama installation; core sales analytics do not.
