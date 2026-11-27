"""Acesso ao data lake do beelink: SQL por stdin no DuckDB remoto, sempre -readonly."""
import json
import subprocess

R = "~/rodado"


def pq(tabela: str) -> str:
    """read_parquet de dataset/tabela do lake."""
    return f"read_parquet('{R}/{tabela}/**/*.parquet')"


def consulta(sql: str, timeout: int = 900) -> list[dict]:
    out = subprocess.run(
        ["ssh", "beelink", "~/bin/duckdb -readonly -json ~/rodado/basedosdados.duckdb"],
        input="SET enable_progress_bar=false; LOAD spatial; SET geometry_always_xy = true;\n" + sql,
        capture_output=True, text=True, timeout=timeout,
    )
    if out.returncode != 0 or "[" not in out.stdout:
        raise RuntimeError(f"DuckDB falhou:\n{out.stderr[-3000:]}\n{out.stdout[-3000:]}")
    return json.loads(out.stdout[out.stdout.index("["):])
