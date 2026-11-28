# 境界を探す二分探索

## 使える条件

`0` から `n - 1` の候補を順に判定すると `False` が続き、ある位置からすべて `True` になるとき、最初の `True` を探せる。昇順の配列で「値が `target` 以上か」を判定すれば、重複があっても最初に条件を満たす位置が分かる。

## 正しさの理由

未判定の候補は半開区間 `[lo, hi)` にある。`lo` より左はすべて `False`、`hi` 以降の有効な添字はすべて `True` に保つ。`mid` が `True` なら境界は `mid` かその左にあり、`False` なら `mid` より右にある。区間が空になった時点で `lo` が境界になる。

```python
from collections.abc import Callable


def first_true(n: int, predicate: Callable[[int], bool]) -> int:
    lo, hi = 0, n
    while lo < hi:
        mid = (lo + hi) // 2
        if predicate(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo
```

## 実装で確認すること

- 空、すべて `False`、すべて `True`、途中で切り替わる配列を試す。
- 結果が `n` なら有効な添字に `True` がない。配列にアクセスする前に確認する。
- 判定が一定時間なら時間計算量は `O(log n)`、追加の空間計算量は `O(1)`。
