from pathlib import Path

from pyfolio_performance import Portfolio


FIXTURE = Path(__file__).parent / "fixtures" / "inline-transfer.xml"


def test_inline_portfolio_transfer_adds_transaction_to_target_depot():
    portfolio = Portfolio(str(FIXTURE))
    depots = {depot.get_name(): depot for depot in portfolio.get_depots()}

    target = next(iter(depots["Testdepot 1"].get_securities().values()))
    source = next(iter(depots["Testdepot 2"].get_securities().values()))

    assert target == 8.0
    assert source == 2.0
