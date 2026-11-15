import importlib
import sys
from pathlib import Path

FIXTURES = Path(__file__).parent / "fixtures" / "original_project"


def _reload_server(monkeypatch, portfolio_file: Path, argv: list[str] | None = None):
    monkeypatch.setenv("PORTFOLIO_FILE", str(portfolio_file))
    monkeypatch.setattr(sys, "argv", argv or ["mcp_server.py"])
    if "mcp_server" not in sys.modules:
        return importlib.import_module("mcp_server")

    return importlib.reload(sys.modules["mcp_server"])


def test_load_portfolio_uses_portfolio_file_env(monkeypatch):
    portfolio_file = FIXTURES / "client69.xml"
    server = _reload_server(monkeypatch, portfolio_file)

    assert server.loaded_file_path == portfolio_file.absolute()


def test_ping_reports_loaded_file_and_runtime_context(monkeypatch):
    portfolio_file = FIXTURES / "client69.xml"
    server = _reload_server(monkeypatch, portfolio_file)

    response = server.ping()

    assert response["loaded_file"] == str(portfolio_file.absolute())
    assert response["portfolio_file_env"] == str(portfolio_file)
    assert response["portfolio_file_arg"] is None
    assert response["auto_load_error"] is None
    assert response["cwd"]
    assert response["python_executable"]


def test_reload_portfolio_uses_currently_loaded_file(monkeypatch):
    env_portfolio_file = FIXTURES / "client69.xml"
    loaded_portfolio_file = FIXTURES / "Issue1898TradeIRRwithPortfolioTransfers.xml"
    server = _reload_server(monkeypatch, env_portfolio_file)

    server.load_portfolio(str(loaded_portfolio_file))
    server.reload_portfolio()

    assert server.loaded_file_path == loaded_portfolio_file.absolute()


def test_cli_portfolio_file_arg_takes_precedence_over_env(monkeypatch):
    env_portfolio_file = FIXTURES / "client69.xml"
    arg_portfolio_file = FIXTURES / "Issue1898TradeIRRwithPortfolioTransfers.xml"
    server = _reload_server(
        monkeypatch,
        env_portfolio_file,
        ["mcp_server.py", str(arg_portfolio_file)],
    )

    response = server.ping()

    assert server.loaded_file_path == arg_portfolio_file.absolute()
    assert response["portfolio_file_arg"] == str(arg_portfolio_file)


def test_load_portfolio_without_arg_respects_cli_default(monkeypatch):
    env_portfolio_file = FIXTURES / "client69.xml"
    arg_portfolio_file = FIXTURES / "Issue1898TradeIRRwithPortfolioTransfers.xml"
    server = _reload_server(
        monkeypatch,
        env_portfolio_file,
        ["mcp_server.py", str(arg_portfolio_file)],
    )

    server.load_portfolio()

    assert server.loaded_file_path == arg_portfolio_file.absolute()


def test_security_lookup_supports_case_insensitive_substring(monkeypatch):
    portfolio_file = FIXTURES / "security_performance_tax_refund.xml"
    server = _reload_server(monkeypatch, portfolio_file)

    result = server.get_security_by_name("basf")

    assert result["security"]["name"] == "Basf SE"
