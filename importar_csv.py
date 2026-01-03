import pandas as pd
import os
from sqlalchemy import create_engine
from urllib.parse import quote_plus

# ===== SENHA =====
PG_PASS_RAW = os.getenv("PG_PASSWORD")

if not PG_PASS_RAW:
    raise Exception("PG_PASSWORD não encontrada")

# 👉 encode da senha (resolve o erro)
PG_PASS = quote_plus(PG_PASS_RAW)

# ===== CONEXÃO =====
engine = create_engine(
    f"postgresql+psycopg2://postgres:{PG_PASS}@localhost:5432/supermercado"
)

# ===== LER CSV =====
df = pd.read_csv("movimento_supermercado.csv")
df["data_movimento"] = pd.to_datetime(df["data_movimento"]).dt.date

# ===== INSERIR =====
df.to_sql(
    "movimento_supermercado",
    engine,
    if_exists="append",
    index=False
)

print(f"✅ {len(df)} registros importados com sucesso")
