"""
AD-HTC Fuel-Enhanced Gas Cycle — FastAPI Web Application
Run:  uvicorn app:app --reload --port 8000
"""
import io
import base64
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).resolve().parent))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from core.thermodynamics import CycleParameters, solve_cycle
from reports.charts import plot_hs_chart, plot_t_hdot_chart
from reports.report_gen import build_text_report

app = FastAPI(title="AD-HTC Analyzer")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

static_dir = Path(__file__).parent / "static"
static_dir.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


class AnalyzeRequest(BaseModel):
    T1: float = 300.0
    P1: float = 101.325
    r_p: float = 10.0
    T3: float = 1400.0
    eta_c: float = 0.85
    eta_t: float = 0.88
    eta_comb: float = 0.98
    LHV: float = 43000.0
    fuel_enhancement: float = 1.0
    T_boil: float = 473.15
    P_boil: float = 1555.0
    T_cond: float = 313.15
    P_cond: float = 7.384
    eta_pump: float = 0.80
    eta_turbine_steam: float = 0.85
    m_steam: float = 1.0


def req_to_params(req: AnalyzeRequest) -> CycleParameters:
    try:
        d = req.model_dump()
    except AttributeError:
        d = req.dict()
    return CycleParameters(**d)


def fig_to_b64(fig: plt.Figure) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    buf.seek(0)
    data = base64.b64encode(buf.read()).decode("utf-8")
    plt.close(fig)
    return data


@app.get("/", response_class=HTMLResponse)
async def root():
    html_path = Path(__file__).parent / "templates" / "index.html"
    return HTMLResponse(content=html_path.read_text(encoding="utf-8"))


@app.post("/api/analyze")
async def analyze(req: AnalyzeRequest):
    try:
        params = req_to_params(req)
        results = solve_cycle(params)
        return {
            "ok": True,
            "gas_states": [
                {"label": st.label, "T": round(st.T, 3), "P": round(st.P, 4),
                 "h": round(st.h, 3), "s": round(st.s, 6), "v": round(st.v, 6)}
                for st in results.gas_states
            ],
            "steam_states": [
                {"label": st.label, "T": round(st.T, 3), "P": round(st.P, 4),
                 "h": round(st.h, 3), "s": round(st.s, 6),
                 "x": round(st.x, 4) if st.x is not None else None}
                for st in results.steam_states
            ],
            "kpi": {
                "w_compressor": round(results.w_compressor, 3),
                "w_turbine": round(results.w_turbine, 3),
                "w_net_gas": round(results.w_net_gas, 3),
                "q_in": round(results.q_in, 3),
                "q_out": round(results.q_out, 3),
                "eta_thermal_gas": round(results.eta_thermal_gas * 100, 2),
                "back_work_ratio": round(results.back_work_ratio * 100, 2),
                "fuel_air_ratio": round(results.fuel_air_ratio, 6),
                "w_pump": round(results.w_pump, 4),
                "w_turbine_steam": round(results.w_turbine_steam, 4),
                "w_net_steam": round(results.w_net_steam, 4),
                "q_boiler": round(results.q_boiler, 4),
                "q_condenser": round(results.q_condenser, 4),
                "eta_thermal_steam": round(results.eta_thermal_steam * 100, 2),
                "eta_combined": round(results.eta_combined * 100, 2),
                "q_total_in": round(results.q_total_in, 3),
                "w_total_net": round(results.w_total_net, 3),
            },
            "charts": {
                "hs": fig_to_b64(plot_hs_chart(results, params)),
                "tq": fig_to_b64(plot_t_hdot_chart(results, params)),
            },
            "report_text": build_text_report(results, params),
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/api/report/text")
async def download_text_report(req: AnalyzeRequest):
    params = req_to_params(req)
    results = solve_cycle(params)
    text = build_text_report(results, params)
    buf = io.BytesIO(text.encode("utf-8"))
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    return StreamingResponse(buf, media_type="text/plain",
        headers={"Content-Disposition": f"attachment; filename=AD_HTC_Report_{ts}.txt"})
