#include <iostream>
using namespace std;
const int INF = 0x7fffffff;
typedef long long ll;
int n, m;
int a[500005];
struct Node
{
	int maxval, cmaxval, minval, cminval, maxcnt, mincnt, lazymin, lazymax, lazyadd;
	ll sum;
} seg[2000005];
void pushup(int u)
{
	seg[u].sum = seg[2 * u].sum + seg[2 * u + 1].sum;
	if (seg[2 * u].maxval == seg[2 * u + 1].maxval)
	{
		seg[u].maxval = seg[2 * u].maxval;
		seg[u].maxcnt = seg[2 * u].maxcnt + seg[2 * u + 1].maxcnt;
		seg[u].cmaxval = max(seg[2 * u].cmaxval, seg[2 * u + 1].cmaxval);
	}
	else if (seg[2 * u].maxval > seg[2 * u + 1].maxval)
	{
		seg[u].maxval = seg[2 * u].maxval;
		seg[u].maxcnt = seg[2 * u].maxcnt;
		seg[u].cmaxval = max(seg[2 * u].cmaxval, seg[2 * u + 1].maxval);
	}
	else
	{
		seg[u].maxval = seg[2 * u + 1].maxval;
		seg[u].maxcnt = seg[2 * u + 1].maxcnt;
		seg[u].cmaxval = max(seg[2 * u].maxval, seg[2 * u + 1].cmaxval);
	}
	if (seg[2 * u].minval == seg[2 * u + 1].minval)
	{
		seg[u].minval = seg[2 * u].minval;
		seg[u].mincnt = seg[2 * u].mincnt + seg[2 * u + 1].mincnt;
		seg[u].cminval = min(seg[2 * u].cminval, seg[2 * u + 1].cminval);
	}
	else if (seg[2 * u].minval < seg[2 * u + 1].minval)
	{
		seg[u].minval = seg[2 * u].minval;
		seg[u].mincnt = seg[2 * u].mincnt;
		seg[u].cminval = min(seg[2 * u].cminval, seg[2 * u + 1].minval);
	}
	else
	{
		seg[u].minval = seg[2 * u + 1].minval;
		seg[u].mincnt = seg[2 * u + 1].mincnt;
		seg[u].cminval = min(seg[2 * u].minval, seg[2 * u + 1].cminval);
	}
}
void PushdownAdd(int u, int l, int r, int v)
{
	seg[u].sum += (r - l + 1ll) * v;
	seg[u].maxval += v;
	seg[u].minval += v;
	if (seg[u].cmaxval != -INF)
		seg[u].cmaxval += v;
	if (seg[u].cminval != INF)
		seg[u].cminval += v;
	if (seg[u].lazymin != -INF)
		seg[u].lazymin += v;
	if (seg[u].lazymax != INF)
		seg[u].lazymax += v;
	seg[u].lazyadd += v;
}
void PushdownMin(int u, int k)
{
	if (seg[u].maxval <= k)
		return;
	seg[u].sum += (k * 1ll - seg[u].maxval) * seg[u].maxcnt;
	if (seg[u].cminval == seg[u].maxval)
		seg[u].cminval = k;
	if (seg[u].minval == seg[u].maxval)
		seg[u].minval = k;
	if (seg[u].lazymin > k)
		seg[u].lazymin = k;
	seg[u].maxval = k;
	seg[u].lazymax = k;
}
void PushdownMax(int u, int k)
{
	if (seg[u].minval > k)
		return;
	seg[u].sum += (k * 1ll - seg[u].minval) * seg[u].mincnt;
	if (seg[u].cmaxval == seg[u].minval)
		seg[u].cmaxval = k;
	if (seg[u].maxval == seg[u].minval)
		seg[u].maxval = k;
	if (seg[u].lazymax < k)
		seg[u].lazymax = k;
	seg[u].minval = k;
	seg[u].lazymin = k;
}
void pushdown(int u, int l, int r)
{
	const int M = (l + r) >> 1;
	if (seg[u].lazyadd)
	{
		PushdownAdd(2 * u, l, M, seg[u].lazyadd);
		PushdownAdd(2 * u + 1, M + 1, r, seg[u].lazyadd);
	}
	if (seg[u].lazymin != -INF)
	{
		PushdownMax(2 * u, seg[u].lazymin);
		PushdownMax(2 * u + 1, seg[u].lazymin);
	}
	if (seg[u].lazymax != INF)
	{
		PushdownMin(2 * u, seg[u].lazymax);
		PushdownMin(2 * u + 1, seg[u].lazymax);
	}
	seg[u].lazyadd = 0;
	seg[u].lazymin = -INF;
	seg[u].lazymax = INF;
}
void build(int u = 1, int l = 1, int r = n)
{
	seg[u].lazymax = INF, seg[u].lazymin = -INF;
	if (l == r)
	{
		seg[u].sum = seg[u].maxval = seg[u].minval = a[l];
		seg[u].cmaxval = -INF, seg[u].cminval = INF;
		seg[u].maxcnt = seg[u].mincnt = 1;
		return;
	}
	int M = (l + r) >> 1;
	build(2 * u, l, M);
	build(2 * u + 1, M + 1, r);
	pushup(u);
}
void ModifyAdd(int L, int R, int v, int u = 1, int l = 1, int r = n)
{
	if (R < l || r < L)
		return;
	if (L <= l && r <= R)
		return PushdownAdd(u, l, r, v);
	int M = (l + r) >> 1;
	pushdown(u, l, r);
	ModifyAdd(L, R, v, 2 * u, l, M);
	ModifyAdd(L, R, v, 2 * u + 1, M + 1, r);
	pushup(u);
}
void ModifyMin(int L, int R, int v, int u = 1, int l = 1, int r = n)
{
	if (R < l || r < L || seg[u].maxval <= v)
		return;
	if (L <= l && r <= R && seg[u].cmaxval < v)
		return PushdownMin(u, v);
	int M = (l + r) >> 1;
	pushdown(u, l, r);
	ModifyMin(L, R, v, 2 * u, l, M);
	ModifyMin(L, R, v, 2 * u + 1, M + 1, r);
	pushup(u);
}
void ModifyMax(int L, int R, int v, int u = 1, int l = 1, int r = n)
{
	if (R < l || r < L || seg[u].minval >= v)
		return;
	if (L <= l && r <= R && seg[u].cminval > v)
		return PushdownMax(u, v);
	int M = (l + r) >> 1;
	pushdown(u, l, r);
	ModifyMax(L, R, v, 2 * u, l, M);
	ModifyMax(L, R, v, 2 * u + 1, M + 1, r);
	pushup(u);
}
ll QuerySum(int L, int R, int u = 1, int l = 1, int r = n)
{
	if (R < l || r < L)
		return 0;
	if (L <= l && r <= R)
		return seg[u].sum;
	int M = (l + r) >> 1;
	pushdown(u, l, r);
	return QuerySum(L, R, 2 * u, l, M) + QuerySum(L, R, 2 * u + 1, M + 1, r);
}
ll QueryMax(int L, int R, int u = 1, int l = 1, int r = n)
{
	if (R < l || r < L)
		return -INF;
	if (L <= l && r <= R)
		return seg[u].maxval;
	int M = (l + r) >> 1;
	pushdown(u, l, r);
	return max(QueryMax(L, R, 2 * u, l, M), QueryMax(L, R, 2 * u + 1, M + 1, r));
}
ll QueryMin(int L, int R, int u = 1, int l = 1, int r = n)
{
	if (R < l || r < L)
		return INF;
	if (L <= l && r <= R)
		return seg[u].minval;
	int M = (l + r) >> 1;
	pushdown(u, l, r);
	return min(QueryMin(L, R, 2 * u, l, M), QueryMin(L, R, 2 * u | 1, M + 1, r));
}
int main()
{
	cin.tie(nullptr)->sync_with_stdio(false);
	cin >> n;
	for (int i = 1; i <= n; i++)
		cin >> a[i];
	build();
	cin >> m;
	for (int i = 1; i <= m; i++)
	{
		int op, l, r, x;
		cin >> op >> l >> r;
		if (op <= 3)
			cin >> x;
		if (op == 1)
			ModifyAdd(l, r, x);
		else if (op == 2)
			ModifyMax(l, r, x);
		else if (op == 3)
			ModifyMin(l, r, x);
		else if (op == 4)
			cout << QuerySum(l, r) << '\n';
		else if (op == 5)
			cout << QueryMax(l, r) << '\n';
		else
			cout << QueryMin(l, r) << '\n';
	}
	return 0;
}