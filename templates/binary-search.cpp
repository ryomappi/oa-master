// predicate(i) is false before the boundary and true from there onward.
// Search indices in [0, n). Return n if none satisfy the predicate.
template <typename Predicate>
int first_true(int n, Predicate predicate) {
    int lo = 0;
    int hi = n;
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (predicate(mid)) {
            hi = mid;
        } else {
            lo = mid + 1;
        }
    }
    return lo;
}
