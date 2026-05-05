def assert_breakdown(result, *, base=None, multiplier=None, discount=None, total=None):
    if base is not None:
        assert result.base == base

    if multiplier is not None:
        assert result.multiplier == multiplier

    if discount is not None:
        assert result.discount == discount

    if total is not None:
        assert result.total == total
