#### 并查集

```cpp
// 最开始要 iota(fa + 1, fa + 1 + n) 初始化父节点
int fa[10005];
int find(int x)
{
    if (fa[x] == x)
        return x;
    return fa[x] = find(fa[x]);
}
void merge(int x, int y)
{
    fa[find(x)] = find(y);
}
```

#### 最小生成树-Kruskal

```cpp
int n, m;
const int N = 2e5 + 5, M = 5e5 + 5;
struct Edge
{
    int u, v;
    long long w;
} edges[M];
struct DSU
{
private:
    int fa[N], size;

public:
    DSU(int n) : size(n)
    {
        for (int i = 1; i <= n; i++)
            fa[i] = i;
    }
    int find(int x)
    {
        if (fa[x] == x)
            return x;
        return fa[x] = find(fa[x]);
    }
    void merge(int x, int y, long long w, long long &ans)
    {
        int fax = find(x), fay = find(y);
        if (fax != fay)
            fa[fax] = fay, size--, ans += w;
    }
    bool IsOne()
    {
        return size == 1;
    }
};
long long Kruskal()
{
    sort(edges, edges + m, [](Edge a, Edge b)
         { return a.w < b.w; });
    DSU dsu(n);
    long long ans = 0;
    for (register int i = 0; i < m; i++)
    {
        auto [u, v, w] = edges[i];
        dsu.merge(u, v, w, ans);
        if (dsu.IsOne())
            break;
    }
    if (dsu.IsOne())
        return ans;
    else
        return -1;
}
int main()
{
    scanf("%d%d", &n, &m);
    for (register int i = 0; i < m; i++)
        scanf("%d%d%lld", &edges[i].u, &edges[i].v, &edges[i].w);
    cout << Kruskal();
    return 0;
}
```

#### 最小生成树-Prim

```cpp
#define int long long
const int N = 200005;
const int INF = 0x3f3f3f3f3f3f3f3f;
bool vis[N];
int dis[N], n, m;
vector<pair<int, int>> edge[N];
int Prim()
{
    memset(dis, 0x3f, sizeof(dis));
    memset(vis, false, sizeof(vis));
    dis[1] = 0;
    priority_queue<pair<int, int>, vector<pair<int, int>>, greater<pair<int, int>>> q;
    q.push({0, 1});
    int tot = 0, ans = 0;
    while (!q.empty())
    {
        int d = q.top().first, x = q.top().second;
        q.pop();
        if (vis[x])
            continue;
        vis[x] = true;
        tot++;
        ans += d;
        if (tot == n)
            break;
        for (auto &e : edge[x])
        {
            int v = e.first, w = e.second;
            if (!vis[v] && w < dis[v])
            {
                dis[v] = w;
                q.push({w, v});
            }
        }
    }

    if (tot != n)
        return -1;
    return ans;
}
signed main()
{
    scanf("%lld%lld", &n, &m);
    while (m--)
    {
        int u, v, w;
        scanf("%lld%lld%lld", &u, &v, &w);
        edge[u].push_back({v, w});
        edge[v].push_back({u, w});
    }
    printf("%lld", Prim());
    return 0;
}
```

#### 单源最短路-边权非负-Dijkstra-堆优化

```cpp
struct Edge{int y, z;};
vector<Edge> g[5005];
set<pair<int, int>> Set;
int n, m, s, t, x, y, z, dist[5005];
int main()
{
    cin >> n >> m >> s >> t;
    while (m--)
        cin >> x >> y >> z, g[x].push_back({y, z}), g[y].push_back({x, z});
    memset(dist, 127, sizeof(dist));
    dist[s] = 0;
    for (int i = 1; i <= n; i++)
        Set.insert({dist[i], i});
    while (!Set.empty())
    {
        int x = Set.begin()->second;
        Set.erase(Set.begin());
        if (x == t || dist[x] == 0x7f7f7f7f)
            break;
        for (auto [y, z] : g[x])
            if (dist[x] + z < dist[y])
                Set.erase({dist[y], y}), dist[y] = dist[x] + z, Set.insert({dist[y], y});
    }
    cout << dist[t];
}
```

#### 单源最短路-边权非负-Dijkstra-无优化

```cpp
struct Edge {int y, z;};
vector<Edge> g[5005];
int n, m, s, t, x, y, z, dist[5005];
bool Set[5005];
int main()
{
    cin >> n >> m >> s >> t;
    while (m--)
        cin >> x >> y >> z, g[x].push_back({y, z}), g[y].push_back({x, z});
    memset(dist, 127, sizeof(dist));
    dist[s] = 0;
    while (1)
    {
        int x = -1;
        for (int i = 1; i <= n; i++)
            if (!Set[i] && dist[i] != 0x7f7f7f7f && (x == -1 || dist[i] < dist[x]))
                x = i;
        if (x == -1 || x == t)
            break;
        Set[x] = true;
        for (auto [y, z] : g[x])
            dist[y] = min(dist[y], dist[x] + z);
    }
    cout << dist[t];
}
```

#### 单源最短路-Bellman-Ford

```cpp
int n, m, s, t, x, y, z, dist[100005];
struct Edge
{
    int x, y, z;
};
vector<Edge> edge;
int main()
{
    cin >> n >> m >> s >> t;
    for (int i = 1; i <= m; i++)
        cin >> x >> y >> z, edge.push_back({x, y, z}), edge.push_back({y, x, z});
    memset(dist, 127, sizeof(dist));
    dist[s] = 0;
    while (1)
    {
        bool ok = false;
        for (auto [x, y, z] : edge)
            if (dist[x] != 0x7f7f7f7f && dist[x] + z < dist[y])
                dist[y] = dist[x] + z, ok = true;
        if (!ok)
            break;
    }
    cout << dist[t];
    return 0;
}
```

#### 单源最短路-SPFA

```cpp
const int N = 10005, M = 20005, INF = 0x3f3f3f3f;
int n, m;
int h[N], e[M], w[M], ne[M], idx;
int dist[N];
bool vis[N]; // 是否在队列中

void add(int a, int b, int c) {
    e[idx] = b, w[idx] = c, ne[idx] = h[a], h[a] = idx++;
}

void spfa(int s) {
    memset(dist, 0x3f, sizeof dist);
    memset(vis, 0, sizeof vis);
    queue<int> q;
    dist[s] = 0, vis[s] = true;
    q.push(s);
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        vis[u] = false;
        for (int i = h[u]; ~i; i = ne[i]) {
            int v = e[i], c = w[i];
            if (dist[v] > dist[u] + c) {
                dist[v] = dist[u] + c;
                if (!vis[v]) {
                    q.push(v);
                    vis[v] = true;
                }
            }
        }
    }
}

// 调用示例：
// memset(h, -1, sizeof h);
// 读入m条边：add(u, v, w);
// spfa(s); // s为起点
// dist[t]即为s到t的最短路（INF表示不可达）
```



#### 判断负环-Bellman-Ford

```cpp
struct Edge {int x, y, z;};
vector<Edge> edge;
int n, m, x, y, z, cnt = 0, dist[2005];
bool ok, res;
int main()
{
    cin >> n >> m;
    for (int i = 1; i <= m; i++)
        cin >> x >> y >> z, edge.push_back({x, y, z});
    for (int i = 1; i <= n; i++)
        edge.push_back({0, i, 0});
    memset(dist, 127, sizeof(dist));
    dist[0] = 0;
    res = false;
    while (1)
    {
        ok = false;
        for (auto [x, y, z] : edge)
            if (dist[x] != 0x7f7f7f7f && dist[x] + z < dist[y])
                dist[y] = dist[x] + z, ok = true;
        if (!ok)
            break;
        if (cnt == n)
        {
            res = true;
            break;
        }
        cnt++;
    }
    puts(res ? "Yes" : "No");
    return 0;
}
```

#### 判断负环-SPFA

```cpp
vector<pair<int, int>> G[1005];
int vis[1005], dis[1005], cnt[1005], n, m, w;
bool spfa() {
    queue<int> q;
    for (int i = 1; i <= n; i++) {
        vis[i] = 1;
        dis[i] = 0;
        q.push(i);
    }
    while (!q.empty()) {
        int x = q.front();
        q.pop();
        vis[x] = 0;
        for (auto e : G[x]) {
            int y = e.second, w = e.first;
            if (dis[y] > dis[x] + w) {
                dis[y] = dis[x] + w;
                cnt[y] = cnt[x] + 1;
                if(cnt[y] >= n)
                    return 1;
                if (!vis[y]) {
                    vis[y] = 1;
                    q.push(y);
                }
            }
        }
    }
    return 0;
}		
```

#### 差分约束

```cpp
const int N = 1005, M = 2005, INF = 0x3f3f3f3f;
int n, m;
int h[N], e[M], w[M], ne[M], idx;
int dist[N], cnt[N]; // cnt[i]：最短路更新次数
bool vis[N];

void add(int a, int b, int c) {
    e[idx] = b, w[idx] = c, ne[idx] = h[a], h[a] = idx++;
}

// 返回：true=有解，false=无解（负环）
bool spfa(int s) {
    memset(dist, 0x3f, sizeof dist);
    memset(vis, 0, sizeof vis);
    memset(cnt, 0, sizeof cnt);
    queue<int> q;
    dist[s] = 0, vis[s] = true;
    q.push(s);
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        vis[u] = false;
        for (int i = h[u]; ~i; i = ne[i]) {
            int v = e[i], c = w[i];
            if (dist[v] > dist[u] + c) {
                dist[v] = dist[u] + c;
                cnt[v] = cnt[u] + 1;
                if (cnt[v] >= n) return false; // 存在负环
                if (!vis[v]) q.push(v), vis[v] = true;
            }
        }
    }
    return true;
}

// 调用示例：
// memset(h, -1, sizeof h);
// 读入m个约束：x[b] - x[a] <= c → add(a, b, c)
// 虚拟源点0，add(0, i, 0) (i=1~n)
// if (spfa(0)) 有解，dist[i]为一组可行解；else 无解
```



#### 多源最短路-Floyd-Warshall

```cpp
int main()
{
    int n, m, k, u, v, z;
    long long g[205][205];
    const long long INF = 0x3f3f3f3f3f3f3f3f;
    cin >> n >> m >> k;
    for (int i = 1; i <= n; i++)
        for (int j = 1; j <= n; j++)
            g[i][j] = INF;
    for (int i = 1; i <= n; i++)
        g[i][i] = 0;
    while (m--)
    {
        cin >> u >> v >> z;
        if (z < g[u][v])
            g[u][v] = z;
    }
    for (int k = 1; k <= n; k++)
        for (int i = 1; i <= n; i++)
            for (int j = 1; j <= n; j++)
                if (g[i][k] != INF && g[k][j] != INF)
                    g[i][j] = min(g[i][j], g[i][k] + g[k][j]);
    while (k--)
    {
        cin >> u >> v;
        if (g[u][v] == INF)
            cout << "impossible" << endl;
        else
            cout << g[u][v] << endl;
    }

    return 0;
}
```

#### 欧拉路径 / 欧拉回路（无向图 + 有向图通用）

```cpp
#include <iostream>
#include <vector>
#include <stack>
using namespace std;

const int N = 1005;
vector<pair<int, int>> g[N]; // 无向图：{v, 边编号}；有向图：{v, -1}
bool used[N * 2]; // 标记边是否被使用
vector<int> path;
int in[N], out[N]; // 有向图：入度/出度；无向图：度数（in[i]）

// 无向图找欧拉路径/回路
void dfs_undir(int u) {
    for (auto &e : g[u]) {
        int v = e.first, id = e.second;
        if (!used[id]) {
            used[id] = true;
            dfs_undir(v);
            path.push_back(u);
        }
    }
}

// 有向图找欧拉路径/回路
void dfs_dir(int u) {
    while (!g[u].empty()) {
        auto e = g[u].back();
        g[u].pop_back();
        int v = e.first;
        dfs_dir(v);
        path.push_back(u);
    }
}

// 无向图判断：
// 欧拉回路：所有点度数为偶数，且图连通
// 欧拉路径：恰好2个点度数为奇数（起点/终点），或0个（回路）
// 有向图判断：
// 欧拉回路：所有点入度=出度，且图连通
// 欧拉路径：恰好1个点出度=入度+1（起点），1个点入度=出度+1（终点），或全相等（回路）
```

####  树的直径 / 重心 / 倍增 LCA

```cpp
const int N = 10005, LOG = 20;
vector<pair<int, int>> g[N]; // {v, w} 带权边；无权则w=1
int dep[N], fa[N][LOG], dis[N]; // dis[u]：根到u的距离
int sz[N], max_sz[N], tot; // 重心相关
int diameter; // 树的直径

// 倍增LCA初始化
void dfs_lca(int u, int f) {
    fa[u][0] = f;
    dep[u] = dep[f] + 1;
    for (int i = 1; i < LOG; i++)
        fa[u][i] = fa[fa[u][i-1]][i-1];
    for (auto &e : g[u]) {
        int v = e.first, w = e.second;
        if (v != f) {
            dis[v] = dis[u] + w;
            dfs_lca(v, u);
        }
    }
}

int lca(int u, int v) {
    if (dep[u] < dep[v]) swap(u, v);
    // 抬到同一深度
    for (int i = LOG-1; i >= 0; i--)
        if (dep[u] - (1 << i) >= dep[v])
            u = fa[u][i];
    if (u == v) return u;
    // 同时上抬
    for (int i = LOG-1; i >= 0; i--)
        if (fa[u][i] != fa[v][i])
            u = fa[u][i], v = fa[v][i];
    return fa[u][0];
}

// 树的直径：两次DFS
int dfs_diam(int u, int f, int &far_node) {
    int max_dis = 0;
    for (auto &e : g[u]) {
        int v = e.first, w = e.second;
        if (v != f) {
            int d = dfs_diam(v, u, far_node) + w;
            diameter = max(diameter, max_dis + d);
            max_dis = max(max_dis, d);
        }
    }
    if (max_dis > dis[far_node]) far_node = u;
    return max_dis;
}

void get_diameter() {
    diameter = 0;
    int u = 1;
    dfs_diam(1, -1, u);
    dfs_diam(u, -1, u);
}

// 树的重心
void dfs_centroid(int u, int f) {
    sz[u] = 1, max_sz[u] = 0;
    for (auto &e : g[u]) {
        int v = e.first;
        if (v != f) {
            dfs_centroid(v, u);
            sz[u] += sz[v];
            max_sz[u] = max(max_sz[u], sz[v]);
        }
    }
    max_sz[u] = max(max_sz[u], tot - sz[u]);
    // 若max_sz[u]最小，则u是重心
}

// 调用示例：
// tot = n; // n为节点数
// dfs_centroid(1, -1); // 找重心
// dfs_lca(1, 0); // LCA初始化（根为1）
// get_diameter(); // 求直径
```

#### 有向无环图-拓扑排序+DP-最长路

```cpp
int RuDu[1505], MaxLu[1505];
vector<int> Quan[1505];
vector<int> Bian[1505];
queue<int> Q;
int main()
{
    int n, m;
    cin >> n >> m;
    for (int i = 1, u, v, w; i <= m; i++)
    {
        cin >> u >> v >> w;
        RuDu[v]++;
        Bian[u].push_back(v);
        Quan[u].push_back(w);
    }
    Q.push(1);
    memset(MaxLu, 0x80, sizeof MaxLu);
    MaxLu[n] = -1;
    MaxLu[1] = 0;
    for (int i = 2; i <= n; i++)
        if (!RuDu[i])
            Q.push(i);
    while (!Q.empty())
    {
        int From = Q.front();
        Q.pop();
        for (int i = 0; (size_t)i < Bian[From].size(); i++)
        {
            int To = Bian[From][i];
            MaxLu[To] = max(MaxLu[To], MaxLu[From] + Quan[From][i]);
            if (!--RuDu[To])
                Q.push(To);
        }
    }
    cout << MaxLu[n] << endl;
}
```

#### 判断有向无环图-拓扑排序

```cpp
struct Solution
{
    int N, M;
    vector<int> g[105];
    int rd[105] = {0};
    void TopoSort()
    {
        queue<int> q;
        int cnt = 0;
        for (int i = 0; i < N; i++)
            if (!rd[i])
                q.push(i);
        while (!q.empty())
        {
            int x = q.front();
            q.pop();
            cnt++;
            for (auto e : g[x])
                if (--rd[e] == 0)
                    q.push(e);
        }
        cout << (cnt == N ? "YES" : "NO") << endl;
    }
    Solution(int _n, int _m) : N(_n), M(_m)
    {
        for (int i = 0, a, b; i < M; i++)
        {
            cin >> a >> b;
            g[a].push_back(b);
            rd[b]++;
        }
        TopoSort();
    }
};
```

#### 快速幂

```cpp
long long qp(long long a, long long b, long long m)
{
    long long base = a, ans = 1;
    while (b)
    {
        if (b & 1)
            ans = (ans * base) % m;
        base = (base * base) % m;
        b >>= 1;
    }
    return ans;
}
```

####  矩阵乘法

```cpp
long long n, m, k, A[505][505], B[505][505], C[505][505] = {0};
const int mod = 1e9 + 7;
int main()
{
    for (register int i = 0; i < n; i++)
        for (register int l = 0; l < m; l++)
            for (register int j = 0; j < k; j++)
                (C[i][j] += (A[i][l] * B[l][j] % mod) + mod) %= mod;
    for (register int i = 0; i < n; i++, puts(""))
        for (register int j = 0; j < k; j++)
            printf("%lld ", C[i][j]);
    return 0;
}
```

#### 矩阵快速幂

```cpp
int n, k;
const int mod = 1e9 + 7;
struct Matrix
{
    long long dat[105][105];
    long long *operator[](int i) {return dat[i];}
};
Matrix operator*(Matrix a, Matrix b)
{
    Matrix c;
    memset(c.dat, 0, sizeof(c.dat));
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            for (int l = 0; l < n; l++)
                (c[i][j] += (a[i][l] * b[l][j] % mod)) %= mod;
    return c;
}
Matrix operator^(Matrix a, int b)
{
    Matrix ans, base = a;
    memset(ans.dat, 0, sizeof(ans.dat));
    for (int i = 0; i < n; i++)
        ans.dat[i][i] = 1;
    while (b > 0)
    {
        if (b & 1)
            ans = ans * base;
        base = base * base;
        b >>= 1;
    }
    return ans;
}
```

####  欧拉筛

```cpp
bool vis[100000010];
int Prime[6000010], cnt;
void OuLaShai(int ed)
{
    for (register int i = 2; i <= ed; i++)
    {
        if (!vis[i])
            Prime[++cnt] = i;
        for (register int j = 1; j <= cnt && Prime[j] * i <= ed; j++)
        {
            vis[Prime[j] * i] = true;
            if (i % Prime[j] == 0)
                break;
        }
    }
}
```

#### 求质数模数意义下的逆元-快速幂

```cpp
int inv(int x) {
    return qp(x, mod - 2, mod);
}
```

#### 递推阶乘逆元

```cpp
void init() {
	fac[0] = 1;
	for (int i = 1; i <= M; i++)
		fac[i] = fac[i - 1] * i % mod;
	inv[M] = qpow(fac[M], mod - 2);
	for (int i = M - 1; i >= 0; i--)
		inv[i] = inv[i + 1] * (i + 1) % mod;
}
```

#### 求解排列组合数

```cpp
init();
inline ll C(ll x, ll y) {
	return fac[x] * inv[x - y] % mod * inv[y] % mod;
}
inline ll A(ll x, ll y) {
	return fac[x] * inv[x - y] % mod;
}
```

#### 递推组合数

```cpp
long long y[1005][1005];
long long C(int i, int j) {
    return y[i + 1][j + 1];
}
int main()
{
    y[1][1] = 1;
    for (int i = 2; i <= k + 1; i++)
        for (int j = 1; j <= i; j++)
            y[i][j] = (y[i - 1][j - 1] + y[i - 1][j]) % mod;
}
```

#### 分块-区改单查

```cpp
int n, t, num, a[50010], add[50010], pos[50010], L[260], R[260], o, l, r, c;
void Update(int l, int r, int c){
	int p = pos[l], q = pos[r];
	if(p == q)
		for (int i = l; i <= r; i++)
			a[i] += c;
	else{
		for (int i = p + 1; i <= q - 1; i++)
			add[i] += c;
		for (int i = l; i <= R[p]; i++)
			a[i] += c;
		for (int i = L[q]; i <= r; i++)
			a[i] += c; 
	}
}
int Query(int r) {
	return a[r] + add[pos[r]];
}
int main() {
	cin >> n;
	t = sqrt(n * 1.);
	num = n / t;
	for (int i = 1; i <= n; i++)
		cin >> a[i],
		pos[i] = (i - 1) / t + 1;
	if(n % t)
		num++; 
	for (int i = 1; i <= num; i++)
		L[i] = (i - 1) * t + 1,
		R[i] = i * t;
	R[num] = n;
	while(n--){
		cin >> o >> l >> r >> c;
		if(o == 0)
			Update(l, r, c);
		else
			cout << Query(r) << endl;
	}
}
```

#### 分块-区改区查

```cpp
int n, t, num, a[50010], add[50010], pos[50010], L[260], R[260], o, l, r, c;
void Update(int l, int r, int c){
	int p = pos[l], q = pos[r];
	if(p == q)
		for (int i = l; i <= r; i++)
			a[i] += c;
	else{
		for (int i = p + 1; i <= q - 1; i++)
			add[i] += c;
		for (int i = l; i <= R[p]; i++)
			a[i] += c;
		for (int i = L[q]; i <= r; i++)
			a[i] += c; 
	}
}
int Query(int r) {
	return a[r] + add[pos[r]];
}
int main() {
	cin >> n;
	t = sqrt(n * 1.);
	num = n / t;
	for (int i = 1; i <= n; i++)
		cin >> a[i],
		pos[i] = (i - 1) / t + 1;
	if(n % t)
		num++; 
	for (int i = 1; i <= num; i++)
		L[i] = (i - 1) * t + 1,
		R[i] = i * t;
	R[num] = n;
	while(n--){
		cin >> o >> l >> r >> c;
		if(o == 0)
			Update(l, r, c);
		else
			cout << Query(r) << endl;
	}
}
```

#### 莫队

```cpp
int n, m, t, now, a[50005], pos[50005], cnt[1000005], ans[200005];
struct Query {
	int l, r, id;
} qs[200005];
void del (int p) {
	cnt[a[p]]--;
	if (!cnt[a[p]])
		now--;
}
void add (int p) {
	if (!cnt[a[p]])
		now++;
	cnt[a[p]]++;
}
int main () {
	cin >> n;
	t = sqrt (n);
	for (int i = 1; i <= n; i++)
		cin >> a[i],
		pos[i] = (i - 1) / t + 1;
	cin >> m;
	for (int i = 1; i <= m; i++)
		cin >> qs[i].l >> qs[i].r,
		qs[i].id = i;
	sort (qs + 1, qs + 1 + m, [](Query a, Query b){
		if (pos[a.l] ^ pos[b.l])
			return pos[a.l] < pos[b.l];
		if (pos[a.l] & 1)
			return a.r < b.r;
		return a.r > b.r;
	});
	int l = 1, r = 0;
	for (int i = 1; i <= m; i++) {
		while (l < qs[i].l) 
			del (l), l++;
		while (l > qs[i].l)
			l--, add (l);
		while (r < qs[i].r)
			r++, add (r);
		while (r > qs[i].r)
			del (r), r--;
		ans[qs[i].id] = now;
	}
	for (int i = 1; i <= m; i++)
		cout << ans[i] << endl;
}
```

#### 笛卡尔树

````cpp
#define int long long
int n, a[10000007], last, ansl, ansr, l[10000007], r[10000007];
stack<int> stk;
signed main()
{
    scanf("%lld", &n);
    for (int i = 1; i <= n; i++)
        scanf("%lld", a + i);
    for (int i = 1; i <= n; i++)
    {
        last = 0;
        while (!stk.empty() && a[stk.top()] > a[i])
            last = stk.top(), stk.pop();
        if (!stk.empty())
            r[stk.top()] = i;
        l[i] = last;
        stk.push(i);
    }
    for (int i = 1; i <= n; i++)
        ansl ^= i * (l[i] + 1), ansr ^= i * (r[i] + 1);
    printf("%lld %lld", ansl, ansr);
}
````

#### 树状数组-单改区查

```cpp
int n, m, l, r, o, c[100005];
int lowbit(int x){
	return x & (-x);
}
void Update(int x, int y){
	for (;x <= n; x += lowbit(x))
		c[x] += y;
}
int Query(int x){
	int ans = 0;
	for(; x; x -= lowbit(x))
		ans += c[x];
	return ans;
}
int Query2(int x){
	int ans = 0;
	for(;x;x-=lowbit(x))
		ans += c[x];
	return ans;
}
```

#### 树状数组-单改区查

```cpp
#define int long long
int n, m, o, x, y, k, a[1000005], c[1000005];
int lowbit(int x) {
	return x & (-x);
}
void update(int x, int y) {
	for (; x <= n; x += lowbit(x))
		c[x] += y;
}
int query(int x) {
	int ans = 0;
	for (; x; x -= lowbit(x))
		ans += c[x];
	return ans;
}
signed main() {
	cin >> n >> m;
	for (int i = 1; i <= n; i++)
		cin >> a[i], update(i, a[i] - a[i - 1]);
	while (m--) {
		cin >> o >> x;
		if (o == 1)
			cin >> y >> k, update(x, k), update(y + 1, -k);
		else
			cout << query(x) << endl;
	}
}
```

#### 树状数组-区改区查

```cpp
#define int long long
int n, m, o, x, y, k, a[1000005], c[1000005], c2[1000005];
int lowbit(int x) {
	return x & (-x);
}
void update(int x, int y) {
	for (int i = x; i <= n; i += lowbit(i))
		c[i] += y, c2[i] += (x - 1) * y;
}
int query(int x) {
	int ans = 0;
	for (int i = x; i; i -= lowbit(i))
		ans += x * c[i] - c2[i];
	return ans;
}
signed main() {
	scanf("%lld%lld", &n, &m);
	for (int i = 1; i <= n; i++)
		scanf("%lld", a + i), update(i, a[i] - a[i - 1]);
	while (m--) {
		scanf("%lld%lld%lld", &o, &x, &y);
		if (o == 1)
			scanf("%lld", &k), update(x, k), update(y + 1, -k);
		else
			printf("%lld\n", query(y) - query(x - 1));
	}
}
```

#### 线段树

```cpp
#define int long long
struct Node {
	int tag = 0, sum, len;
} seg[4000005];
int n, m, o, x, y, k, a[1000005];
void Update(int u) {
	seg[u].sum = seg[2 * u].sum + seg[2 * u + 1].sum;
}
void Build(int u, int L, int R) {
	seg[u].len = R - L + 1;
	if(L == R)
		seg[u].sum = a[L];
	else {
		int M = L + R >> 1;
		Build(2 * u, L, M);
		Build(2 * u + 1, M + 1, R);
		Update(u);
	}
}
void MakeTag(int u, int k) {
	seg[u].sum += seg[u].len * k;
	seg[u].tag += k;
}
void Pushdown(int u) {
	if(seg[u].tag)
		MakeTag(2 * u, seg[u].tag),
		MakeTag(2 * u + 1, seg[u].tag),
		seg[u].tag = 0;
}
int Query(int u, int L, int R, int l, int r){
	if(L >= l && R <= r)
		return seg[u].sum;
	int M = L + R >> 1;
	Pushdown(u);
	if(r <= M)
		return Query(2 * u, L, M, l, r);
	else if(l > M)
		return Query(2 * u + 1, M + 1, R, l, r);
	return Query(2 * u, L, M, l, M) + Query(2 * u + 1, M + 1, R, M + 1, r);
}
void Modify(int u, int L, int R, int l, int r, int k){
	if(L >= l && R <= r)
		MakeTag(u, k);
	else{
		int M = L + R >> 1;
		Pushdown(u);
		if(r <= M)
			Modify(2 * u, L, M, l, r, k);
		else if (l > M)
			Modify(2 * u + 1, M + 1, R, l, r, k);
		else
			Modify(2 * u, L, M, l, M, k),
			Modify(2 * u + 1, M + 1, R, M + 1, r, k);
		Update(u);
	} 
}
signed main(){
	cin >> n >> m;
	for (int i = 1; i <= n ; i ++)
		cin >> a[i];
	Build(1, 1, n);
	while(m --){
		cin >> o >> x >> y;
		if(o == 1)	
			cin >> k, Modify(1, 1, n, x, y, k);
		else
			cout << Query(1, 1, n, x, y) << endl; 
	}
}
```

#### 可持久化线段树

```cpp
int cnt, n, m, L, R, k, l[6400320], r[6400320], sum[6400320], a[200010], b[200010], T[200010];
int Build(int L, int R) {
	int num = ++cnt;
	if(L != R) {
		int M = L + R >> 1;
		l[num] = Build(L, M);
		r[num] = Build(M + 1, R);
	}
	return num;
}
int Change(int p, int L, int R, int x) {
	int num = ++cnt;
	l[num] = l[p], r[num] = r[p], sum[num] = sum[p] + 1;
	if(L != R) {
		int M = L + R >> 1;
		if(x <= M)
			l[num] = Change(l[p], L, M, x);
		else
			r[num] = Change(r[p], M + 1, R, x);
	}
	return num;
}
int Query(int u, int v, int L, int R, int k){
	if(L == R)
		return b[L];
	int M = L + R >> 1, num = sum[l[v]] - sum[l[u]];
	if(num >= k)
		return Query(l[u], l[v], L, M, k);
	return Query(r[u], r[v], M + 1, R, k - num); 
} 
int main() {
	scanf("%d%d", &n, &m);
	for (int i = 1; i <= n; i++)
		scanf("%d", &a[i]), b[i] = a[i];
	sort(b + 1, b + 1 + n);
	int s = unique(b + 1, b + 1 + n) - b - 1;
	T[0] = Build(1, s); 
	for (int i = 1; i <= n; i++) 
	{
		int x = lower_bound(b + 1, b + 1 + s, a[i]) - b;
		T[i] = Change(T[i - 1], 1, s, x);
	}
	while(m--){
		scanf("%d%d%d", &L, &R, &k);
		printf("%d\n", Query(T[L - 1], T[R], 1, s, k));
	}
}
```

#### 吉司机线段树

```cpp
#include <iostream>
using namespace std;
const int INF = 0x7fffffff;
typedef long long ll;
int n, m;
int a[500005];
struct Node {
	int maxval, cmaxval, minval, cminval, maxcnt, mincnt, lazymin, lazymax, lazyadd;
	ll sum;
} seg[2000005];
void pushup(int u) {
	seg[u].sum = seg[2 * u].sum + seg[2 * u + 1].sum;
	if (seg[2 * u].maxval == seg[2 * u + 1].maxval) {
		seg[u].maxval = seg[2 * u].maxval;
		seg[u].maxcnt = seg[2 * u].maxcnt + seg[2 * u + 1].maxcnt;
		seg[u].cmaxval = max(seg[2 * u].cmaxval, seg[2 * u + 1].cmaxval);
	} else if (seg[2 * u].maxval > seg[2 * u + 1].maxval) {
		seg[u].maxval = seg[2 * u].maxval;
		seg[u].maxcnt = seg[2 * u].maxcnt;
		seg[u].cmaxval = max(seg[2 * u].cmaxval, seg[2 * u + 1].maxval);
	} else {
		seg[u].maxval = seg[2 * u + 1].maxval;
		seg[u].maxcnt = seg[2 * u + 1].maxcnt;
		seg[u].cmaxval = max(seg[2 * u].maxval, seg[2 * u + 1].cmaxval);
	}
	if (seg[2 * u].minval == seg[2 * u + 1].minval) {
		seg[u].minval = seg[2 * u].minval;
		seg[u].mincnt = seg[2 * u].mincnt + seg[2 * u + 1].mincnt;
		seg[u].cminval = min(seg[2 * u].cminval, seg[2 * u + 1].cminval);
	} else if (seg[2 * u].minval < seg[2 * u + 1].minval) {
		seg[u].minval = seg[2 * u].minval;
		seg[u].mincnt = seg[2 * u].mincnt;
		seg[u].cminval = min(seg[2 * u].cminval, seg[2 * u + 1].minval);
	} else {
		seg[u].minval = seg[2 * u + 1].minval;
		seg[u].mincnt = seg[2 * u + 1].mincnt;
		seg[u].cminval = min(seg[2 * u].minval, seg[2 * u + 1].cminval);
	}
}
void PushdownAdd(int u, int l, int r, int v) {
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
void PushdownMin(int u, int k) {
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
void PushdownMax(int u, int k) {
	if (seg[u].minval > k) return;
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
void pushdown(int u, int l, int r) {
	const int M = (l + r) >> 1;
	if (seg[u].lazyadd) {
		PushdownAdd(2 * u, l, M, seg[u].lazyadd);
		PushdownAdd(2 * u + 1, M + 1, r, seg[u].lazyadd);
	}
	if (seg[u].lazymin != -INF) {
		PushdownMax(2 * u, seg[u].lazymin);
		PushdownMax(2 * u + 1, seg[u].lazymin);
	}
	if (seg[u].lazymax != INF) {
		PushdownMin(2 * u, seg[u].lazymax);
		PushdownMin(2 * u + 1, seg[u].lazymax);
	}
	seg[u].lazyadd = 0;
	seg[u].lazymin = -INF;
	seg[u].lazymax = INF;
}
void build(int u = 1, int l = 1, int r = n) {
	seg[u].lazymax = INF, seg[u].lazymin = -INF;
	if (l == r) {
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
void ModifyAdd(int L, int R, int v, int u = 1, int l = 1, int r = n) {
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
void ModifyMin(int L, int R, int v, int u = 1, int l = 1, int r = n) {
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
void ModifyMax(int L, int R, int v, int u = 1, int l = 1, int r = n) {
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
ll QuerySum(int L, int R, int u = 1, int l = 1, int r = n) {
	if (R < l || r < L)
		return 0;
	if (L <= l && r <= R)
		return seg[u].sum;
	int M = (l + r) >> 1;
	pushdown(u, l, r);
	return QuerySum(L, R, 2 * u, l, M) + QuerySum(L, R, 2 * u + 1, M + 1, r);
}
ll QueryMax(int L, int R, int u = 1, int l = 1, int r = n) {
	if (R < l || r < L)
		return -INF;
	if (L <= l && r <= R)
		return seg[u].maxval;
	int M = (l + r) >> 1;
	pushdown(u, l, r);
	return max(QueryMax(L, R, 2 * u, l, M), QueryMax(L, R, 2 * u + 1, M + 1, r));
}
ll QueryMin(int L, int R, int u = 1, int l = 1, int r = n) {
	if (R < l || r < L)
		return INF;
	if (L <= l && r <= R)
		return seg[u].minval;
	int M = (l + r) >> 1;
	pushdown(u, l, r);
	return min(QueryMin(L, R, 2 * u, l, M), QueryMin(L, R, 2 * u | 1, M + 1, r));
}
int main() {
	cin.tie(nullptr)->sync_with_stdio(false);
	cin >> n;
	for (int i = 1; i <= n; i++) cin >> a[i];
	build();
	cin >> m;
	for (int i = 1; i <= m; i++) {
		int op, l, r, x;
		cin >> op >> l >> r;
		if (op <= 3) cin >> x;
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
```

#### 带权并查集

```cpp
const int MAXN = 1e5 + 10;
int parent[MAXN];
long long weight[MAXN];
void init(int n) {
    for (int i = 0; i <= n; i++) {
        parent[i] = i;
        weight[i] = 0;
    }
}
int find(int x) {
    if (parent[x] != x) {
        int orig_parent = parent[x];
        parent[x] = find(parent[x]);
        weight[x] += weight[orig_parent];
    }
    return parent[x];
}
bool unite(int x, int y, long long val) {
    int root_x = find(x);
    int root_y = find(y);
    if (root_x == root_y) {
        return (weight[x] - weight[y] == val);
    }
    parent[root_x] = root_y;
    weight[root_x] = weight[y] + val - weight[x];
    return true;
}
long long get_weight(int x, int y) {
    find(x);
    find(y);
    return weight[x] - weight[y];
}
bool same(int x, int y) {
    return find(x) == find(y);
}

```

#### 可撤销并查集

```cpp
int n, q, fa[1000005], sz[1000005];
stack<pair<int, int>> history;
int find(int x) {
	if (fa[x] == x)
		return x;
	return find(fa[x]);
}
void MERGE(int x, int y){
	int fax = find(x);
	int fay = find(y);
	if (sz[fax] > sz[fay])
		swap(fax, fay);
	history.emplace(fax, fay);
	fa[fax] = fay;
	sz[fay] += sz[fax];
}
bool CHECK(int x, int y) {
	return find(x) == find(y);
}
void UNDO() {
	if (history.empty())
		return;
	pair<int, int> his = history.top();
	history.pop();
	int fx = his.first;
	int fy = his.second;
	fa[fx] = fx;
	sz[fy] -= sz[fx];
}
int main(){
	cin >> n >> q;
	for (int i = 1; i <= n; i++)
		fa[i] = i, sz[i] = 1;
	for (int i = 1; i <= q; i++) {
		int op, x, y;
		cin >> op;
		if (op == 1) {
			cin >> x >> y;
			MERGE(x, y);
		} else if (op == 2) 
			UNDO();
		else {
			cin >> x >> y;
			puts(CHECK(x, y) ? "YES" : "NO");
		}
	}
}
```

#### 线段树分治

```cpp
#define int long long
using namespace std;
int n, m, fa[400005], sz[400005], k;
using History = pair<int, int>;
stack<History> his;
vector<array<int, 2>> seg[400005];
bool ans[400005];
int find (int x) {
	if (fa[x] == x)
		return x;
	return find(fa[x]);
}
void merge (int x, int y) {
	x = find (x), y = find (y);
	if (sz[x] > sz[y])
		swap (x, y);
	his.push({x, y});
	fa[x] = y;
	sz[y] += sz[x];
}
void insert (int u, int L, int R, int l, int r, array<int, 2> w) {
	if (l > R || r < L)
		return;
	if (l <= L && R <= r) {
		seg[u].emplace_back (w);
		return;
	}
	int mid = L + R >> 1;
	insert (2 * u, L, mid, l, r, w);
	insert (2 * u + 1, mid + 1, R, l, r, w);
}
void solve (int u, int l, int r) {
	int flag = 0, cnt = 0;
	for (auto w : seg[u]) {
		merge (w[0], w[1] + n);
		merge (w[1], w[0] + n);
		cnt += 2;
		if (find (w[1]) == find (w[0])) {
			flag = 1;
			break;
		}
	}
	if (!flag) {
		int mid = l + r >> 1;
		if (l == r)
			ans[l] = 1;
		else {
			solve (2 * u, l, mid);
			solve (2 * u + 1, mid + 1, r);
		}
	}
	while (cnt--) {
		int fax, fay;
		tie(fax, fay) = his.top();
		his.pop();
		fa[fax] = fax;
		sz[fay] -= sz[fax];
	}
}
signed main () {
	cin >> n >> m >> k;
	for (int i = 1; i <= n * 2; i++)
		fa[i] = i;
	for (int i = 1, x, y, l, r; i <= m; i++) {
		cin >> x >> y >> l >> r;
		insert (1, 1, k, l + 1, r, {x, y});
	}
	solve (1, 1, k);
	for (int i = 1; i <= k; i++)
		puts (ans[i] ? "Yes" : "No");
	return 0;
}
```

#### 种类并查集（扩展域并查集）

```cpp
int N, K, ans, op, X, Y;
class DSU
{
    vector<int> fa;

public:
    DSU(int n) : fa(3 * n + 1)
    {
        iota(fa.begin() + 1, fa.end(), 1);
    }
    int find(int x)
    {
        if (fa[x] == x)
            return x;
        return fa[x] = find(fa[x]);
    }
    DSU &merge(int x, int y)
    {
        int fax = find(x), fay = find(y);
        if (fax != fay)
            fa[fax] = fay;
        return *this;
    }
    bool same(int x, int y)
    {
        return find(x) == find(y);
    }
};
int main()
{
    cin >> N >> K;
    DSU dsu(N);
    while (K--)
    {
        cin >> op >> X >> Y;
        if (X > N || Y > N || (op == 2 && X == Y))
            ans++;
        else if (op == 1)
            if (dsu.same(X + N, Y) || dsu.same(X, Y + N))
                ans++;
            else
                dsu.merge(X, Y).merge(X + N, Y + N).merge(X + 2 * N, Y + 2 * N);
        else if (dsu.same(X, Y) || dsu.same(X, Y + N))
            ans++;
        else
            dsu.merge(X + N, Y).merge(X + 2 * N, Y + N).merge(X, Y + 2 * N);
    }
    cout << ans;
    return 0;
}
```

#### 非严格次小生成树

```cpp
const int MAXN = 1e5 + 5;
const int MAXM = 2e5 + 5;
const int LOG = 20;
vector<int> G[MAXN];
vector<int> MST[MAXN];
int dep[MAXN];
int fa[MAXN][LOG];
int mx[MAXN][LOG];
map<pair<int,int>, int>mp;
void dfs(int u, int v) {
	dep[u] = dep[v] + 1;
	fa[u][0] = v;
	mx[u][0] = mp[ {u, v}];
	for (int i = 1; i < LOG; ++i) {
		fa[u][i] = fa[fa[u][i - 1]][i - 1];
		mx[u][i] = max(mx[u][i - 1], mx[fa[u][i - 1]][i - 1]);
	}
	for (int w : MST[u])
		if (w != v)
			dfs(w, u);
}
int mxed(int u, int v) {
	if (dep[u] < dep[v])
		swap(u, v);
	int res = 0;
	for (int i = LOG - 1; i >= 0; --i)
		if (dep[u] - (1 << i) >= dep[v]) {
			res = max(res, mx[u][i]);
			u = fa[u][i];
		}
	if (u != v) {
		for (int i = LOG - 1; i >= 0; --i)
			if (fa[u][i] != fa[v][i]) {
				res = max({res, mx[u][i], mx[v][i]});
				u = fa[u][i];
				v = fa[v][i];
			}
		res = max({res, mx[u][0], mx[v][0]});
	}
	return res;
}
int n, m, q;
struct Edge {
	int u, v;
	int w;
} edges[MAXM];
struct DSU {
	private:
		int fa[MAXN], size;

	public:
		DSU(int n) : size(n) {
			for (int i = 1; i <= n; i++)
				fa[i] = i;
		}
		int find(int x) {
			if (fa[x] == x)
				return x;
			return fa[x] = find(fa[x]);
		}
		bool merge(int x, int y, int w, int &ans) {
			int fax = find(x), fay = find(y);
			if (fax != fay) {
				fa[fax] = fay;
				size--;
				ans += w;
				return true;
			}
			return false;
		}
		bool IsOne() {
			return size == 1;
		}
};
int Kruskal() {
	sort(edges, edges + m, [](Edge a, Edge b) {
		return a.w < b.w;
	});
	DSU dsu(n);
	int ans = 0;
	for (int i = 0; i < m; i++) {
		int u = edges[i].u, v = edges[i].v;
		int w = edges[i].w;
		if(dsu.merge(u, v, w, ans)) {
			MST[u].push_back(v);
			MST[v].push_back(u);
		}
		if (dsu.IsOne())
			break;
	}
	return ans;
}
int main() {
	cin >> n >> m;
	for (int i = 0, a, b, c; i < m; i++) {
		cin >> a >> b >> c;
		G[a].push_back(b);
		G[b].push_back(a);
		mp[ {a, b}] = mp[ {b, a}] = c;
		edges[i] = {a, b, c};
	}
	int ans = Kruskal();
	dep[1] = 1;
	dfs(1, 1);
	cin >> q;
	while(q--) {
		int a, b;
		cin >> a >> b;
		cout << (fa[a][0] == b || fa[b][0] == a ? ans : ans + mp[ {a, b}] - mxed(a, b)) << endl;
	}
	return 0;
}
```

#### tarjan 强连通分量

```cpp
int N, M, a, b, scc[10005], dfn[10005], low[10005], scccnt, cnt;
vector<int>G[10005];
stack<int>stk;
void dfs(int u) {
	low[u] = dfn[u] = ++cnt;
	stk.push(u);
	for (auto v : G[u])
		if (!dfn[v])
			dfs(v), low[u] = min(low[u], low[v]);
		else if (!scc[v])
			low[u] = min(low[u], dfn[v]);
	if (low[u] == dfn[u]) {
		scccnt++;
		while (1) {
			int v = stk.top();
			scc[v] = scccnt;
			stk.pop();
			if (v == u)
				break;
		}
	}
}
void tarjan() {
	scccnt = cnt = 0;
	while (!stk.empty())
		stk.pop();
	for (int i = 1 ; i <= N ; i ++)
		scc[i] = dfn[i] = low[i] = 0;
	for (int i = 1 ; i <= N; i ++)
		if (!dfn[i])
			dfs(i);
}
int main() {
	while (cin >> N >> M && N && M) {
		for (auto &g : G)
			g.clear();
		while (M--)
			cin >> a >> b, G[a].push_back(b);
		tarjan();
		puts(scccnt == 1 ? "Yes" : "No");
	}
}
```

#### 2-SAT

```cpp
const int N = 2000005;
int scc[N], dfn[N], n, m, c, d, a, b, cnt, low[N], scccnt;
int stk[N];
int top = 0;
vector<int> G[N];
int read()
{
    int k=0,f=1;
    char c=getchar();
    while(c<'0'||c>'9')
    {
        if(c=='-')f=-1;
        c=getchar();
    }
    while(c>='0'&&c<='9')k=k*10+c-'0',c=getchar();
    return k*f;
}
void dfs(int u){
	dfn[u] = low[u] = ++cnt;
	stk[top++] = u;
	for (auto v : G[u])
		if(!dfn[v])
			dfs(v), low[u] = min(low[u], low[v]);
		else if(!scc[v])
			low[u] = min(low[u], dfn[v]);
	if(dfn[u] == low[u]){
		scccnt++;
		while(true){
			int v = stk[--top];
			scc[v] = scccnt;
			if(v == u) break;
		}
	}
}
int main(){
	n = read(), m = read();
	while(m--){
		c = read(), a = read(), d = read(), b = read(); 
		if(a && b){
			G[c].push_back(d + n);
			G[d].push_back(c + n);
		}
		if(a && !b){
			G[c].push_back(d);
			G[d + n].push_back(c + n);
		}
		if(!a && b){
			G[c + n].push_back(d + n);
			G[d].push_back(c);
		}
		if(!a && !b){
			G[c + n].push_back(d);
			G[d + n].push_back(c);
		}
	}
	for(int i = 1; i <= 2 * n; i++)
		if(!dfn[i])
			dfs(i);
	for(int i = 1; i <= n; i++)
		if(scc[i] == scc[i + n]){
			puts("IMPOSSIBLE");
			return 0;
		}
	puts("POSSIBLE");
	for(int i = 1; i <= n; i++)
		putchar((scc[i] > scc[i + n]) + '0'),
		putchar(' ');
}
```

#### 缩点

```cpp
int n, m, a[10005], x, y, scc[10005], low[10005], dfn[10005], cnt, scccnt, in[10005],  a1[10005], f[10005];
vector<int>G[10005], G2[10005];
queue<int>q;
stack<int>stk;
void dfs(int u) {
	dfn[u] = low[u] = ++cnt;
	stk.push(u);
	for (auto v : G[u])
		if (!dfn[v])
			dfs(v), low[u] = min(low[u], low[v]);
		else if (!scc[v])
			low[u] = min(low[u], dfn[v]);
	if (low[u] == dfn[u]) {
		scccnt++;
		while (1) {
			int v = stk.top();
			stk.pop();
			scc[v] = scccnt;
			a1[scccnt] += a[v];
			if (v == u)
				break;
		}
	}
}
void tarjan() {
	for (int i = 1; i <= n ; i ++)
		if (!dfn[i])
			dfs(i);
}
int TopoSort() {
	for (int i = 1 ; i <= scccnt; i ++)
		f[i] = a1[i];
	for (int i = 1 ; i <= scccnt; i ++)
		if (!in[i])
			q.push(i);
	while (!q.empty()) {
		int x = q.front();
		q.pop();
		for (auto y : G2[x]) {
			f[y] = max(f[y], f[x] + a1[y]);
			if (!--in[y])
				q.push(y);
		}
	}
	return *max_element(f + 1, f + 1 + scccnt);
}
int main() {
	scanf("%d%d", &n, &m);
	for (int i = 1; i <= n; i ++)
		scanf("%d", a + i);
	while (m--)
		scanf("%d%d", &x, &y), G[x].push_back(y);
	tarjan();
	for (int i = 1 ; i <= n ; i ++)
		for (auto j : G[i])
			if (scc[i] != scc[j])
				G2[scc[i]].push_back(scc[j]), in[scc[j]]++;
	printf("%d", TopoSort());
}
```

#### 割点

```cpp
int T, n, m, u, v, dfn[100005], low[100005], cnt;
bool cut[100005];
std::vector<int> g[100005];
void tarjan(int u, int rt)
{
    int rc = 0;
    low[u] = dfn[u] = ++cnt;
    for (auto v : g[u])
        if (!dfn[v])
        {
            tarjan(v, rt);
            low[u] = std::min(low[u], low[v]);
            if (low[v] >= dfn[u] && u != rt)
                cut[u] = true;
            if (u == rt)
                rc++;
        }
        else
            low[u] = std::min(low[u], dfn[v]);
    if (u == rt && rc > 1)
        cut[u] = true;
}
int main()
{
    scanf("%d%d", &n, &m);
    for (int i = 1; i <= m; i++)
        scanf("%d%d", &u, &v), g[u].push_back(v), g[v].push_back(u);
    for (int i = 1; i <= n; i++)
        if (!dfn[i])
            tarjan(i, i);
    int cnt = 0;
    for (int i = 1; i <= n; i++)
        if (cut[i])
            cnt++;
    printf("%d\n", cnt);
    for (int i = 1; i <= n; i++)
        if (cut[i])
            printf("%d ", i);
    return 0;
}
```

#### 割边

```cpp
int T, n, m, u, v, cnt, dfn[100005], low[100005], qcnt;
std::pair<int, int> br[100005];
bool cut[100005];
std::vector<int> g[100005];
void tarjan(int u, int fa)
{
    low[u] = dfn[u] = ++cnt;
    for (auto v : g[u])
        if (!dfn[v])
        {
            tarjan(v, u);
            low[u] = std::min(low[u], low[v]);
			if (dfn[u] < low[v]) {
            	br[++qcnt] = {std::min(u, v), std::max(u, v)};
            }
        }
        else if(v != fa)
            low[u] = std::min(low[u], dfn[v]);
}
int main()
{
    scanf("%d%d", &n, &m);
    for (int i = 1; i <= m; i++)
        scanf("%d%d", &u, &v), g[u].push_back(v), g[v].push_back(u);
    for (int i = 1; i <= n; i++)
        if (!dfn[i])
            tarjan(i, -1);
    std::sort(br + 1, br + 1 + qcnt, [](auto a, auto b){
    	if(a.first != b.first)
    		return a.first < b.first;
    	return a.second < b.second;
	});
    for (int i = 1; i <= qcnt; i++)
        printf("%d %d\n", br[i].first, br[i].second);
    return 0;
}
```

#### 点双连通分量

```cpp
class Solution
{
    int N = 0, M, res = 0, cnt = 0, dcccnt = 0, r, low[1010] = {0}, dfn[1010] = {0};
    vector<int> dcc[1010], G[1010];
    stack<int> st;
    bool cut[1010] = {false};
    unsigned long long tot = 1;
    void tarjan(int u)
    {
        dfn[u] = low[u] = ++cnt;
        st.push(u);
        if (u == r && G[u].empty())
        {
            dcccnt++;
            dcc[dcccnt].push_back(u);
            return;
        }
        int son = 0;
        for (auto v : G[u])
        {
            if (!dfn[v])
            {
                tarjan(v);
                low[u] = min(low[u], low[v]);
                if (dfn[u] <= low[v])
                {
                    son++;
                    if (u != r || son > 1)
                        cut[u] = true;
                    ++dcccnt;
                    int x;
                    do
                    {
                        x = st.top();
                        st.pop();
                        dcc[dcccnt].push_back(x);
                    } while (x != v);
                    dcc[dcccnt].push_back(u);
                }
            }
            else
                low[u] = min(low[u], dfn[v]);
        }
    }

public:
    int main(int T)
    {
        cin >> M;
        if (!M)
            return 1;
        for (int i = 1, u, v; i <= M; i++)
        {
            cin >> u >> v;
            G[u].push_back(v);
            G[v].push_back(u);
            N = max({N, u, v});
        }
        for (r = 1; r <= N; r++)
            if (!dfn[r])
                tarjan(r);
        for (int i = 1; i <= dcccnt; i++)
        {
            int cutcnt = 0;
            for (auto u : dcc[i])
                if (cut[u])
                    cutcnt++;
            if (cutcnt == 0)
                res += 2, tot *= dcc[i].size() * (dcc[i].size() - 1) / 2;
            else if (cutcnt == 1)
                res++, tot *= dcc[i].size() - 1;
        }
        cout << "Case " << T << ": " << res << " " << tot << endl;
        return 0;
    }
};
```

#### 边双连通分量

```cpp
int n, m, u, v, cnt, dfn[5005], low[5005], inbcc[5005], du[5005], nbcc, tot, ans;
bool br[10005];
vector<pair<int, int>> g[5005];
void tarjan(int u, int edge) {
	low[u] = dfn[u] = ++cnt;
	for (auto e : g[u]) {
		int v = e.first, id = e.second;
		if (id == edge)
			continue;
		if (!dfn[v]) {
			tarjan(v, id);
			low[u] = min(low[u], low[v]);
			if (low[v] > dfn[u])
				br[id] = true;
		} else
			low[u] = min(low[u], dfn[v]);
	}
}
void DFS(int x, int nBCC) {
	inbcc[x] = nBCC;
	for (auto e : g[x]) {
		int v = e.first, id = e.second;
		if (br[id] || inbcc[v])
			continue;
		DFS(v, nBCC);
	}
}

int main() {
	scanf("%d%d", &n, &m);
	tot = 0;
	for (int i = 1; i <= m; i++) {
		scanf("%d%d", &u, &v);
		g[u].push_back({v, ++tot});
		g[v].push_back({u, tot});
	}
	memset(dfn, 0, sizeof(dfn));
	cnt = 0;
	for (int i = 1; i <= n; i++)
		if (!dfn[i])
			tarjan(i, 0);
	memset(inbcc, 0, sizeof(inbcc));
	nbcc = 0;
	for (int i = 1; i <= n; i++)
		if (!inbcc[i])
			DFS(i, ++nbcc);
	for (int i = 1; i <= n; i++) {
		for (auto e : g[i]) {
			int j = e.first;
			if (inbcc[i] != inbcc[j])
				du[inbcc[i]]++,
				du[inbcc[j]]++;
		}
	}
	for (int i = 1; i <= nbcc; i++)
		if(du[i] == 2)
			ans++;
	cout << (ans + 1) / 2;
	return 0;
}
```

#### 圆方树

```cpp
int n, m, q, r, cnt, nodecnt, dcccnt, dfn[500005], low[500005], dep[1000005], fa[1000005][22];
vector<int> G[500005], nG[1000005];
stack<int> st;
void tarjan(int u) {
	dfn[u] = low[u] = ++cnt;
	st.push(u);
	for (auto v : G[u]) {
		if (!dfn[v]) {
			tarjan(v);
			low[u] = min(low[u], low[v]);
			if(dfn[u] <= low[v]) {
				nodecnt++;
				nG[nodecnt].push_back(u);
				nG[u].push_back(nodecnt);
				while (st.top() != v) {
					nG[st.top()].push_back(nodecnt);
					nG[nodecnt].push_back(st.top());
					st.pop();
				}
				nG[nodecnt].push_back(v);
				nG[v].push_back(nodecnt);
				st.pop();
			}
		} else low[u] = min(low[u], dfn[v]);
	}
}
void dfs(int u, int v) {
	dep[u] = dep[v] + 1;
	fa[u][0] = v;
	for (int i = 1; i <= 20; i++)
		fa[u][i] = fa[fa[u][i - 1]][i - 1];
	for (auto w : nG[u])
		if(w != v)
			dfs(w, u);
}
int LCA(int u, int v) {
	if(dep[u] < dep[v])
		swap(u, v);
	for (int i = 20; i >= 0; i--)
		if(dep[u] - (1 << i) >= dep[v])
			u = fa[u][i];
	if (u == v)
		return u;
	for (int i = 20; i >= 0; i--)
		if(fa[u][i] != fa[v][i])
			u = fa[u][i], v = fa[v][i];
	return fa[u][0];
}
int main() {
	cin >> n >> m;
	nodecnt = n;
	for (int i = 1, u, v; i <= m; i++) {
		cin >> u >> v;
		G[u].push_back(v);
		G[v].push_back(u);
	}
	tarjan(1);
	dfs(1, 0);
	cin >> q;
	while (q--) {
		int u, v;
		cin >> u >> v;
		cout << ((dep[u] + dep[v] - 2 * dep[LCA(u, v)] + 1) >> 1) + 1 << endl;
	}
}
```

#### 判断二分图

```cpp
int n, m, u, v, c[100005];
vector<int> G[100005];
bool dfs(int u, int C) {
	c[u] = C;
	for (auto v : G[u]) {
		if (c[v] == C)
			return false;
		if (!c[v] && !dfs(v, -C))
			return false;
	}
	return true;
}
int main() {
	cin >> n >> m;
	while (m--) {
		cin >> u >> v;
		G[u].push_back(v);
		G[v].push_back(u);
	}
	for (int i = 1; i <= n; i++)
		if (!c[i])
			if(!dfs(i, 1))
				return puts("No"), 0;
	puts("Yes");
}
```

#### 二分图最大匹配

```cpp
int n1, n2, m, u, v, p[505];
vector<int> G[505];
bool b[505];
bool match(int u) {
	b[u] = true;
	for (auto v : G[u])
		if (!p[v] || (!b[p[v]] && match(p[v]))) {
			p[v] = u;
			return true;
		}
	return false;
}
int main() {
	cin >> n1 >> n2 >> m;
	while (m--) {
		cin >> u >> v;
		G[u].push_back(v);
	}
	int ans = 0;
	for (int i = 1; i <= n1; i++) {
		memset(b, false, sizeof(b));
		if (match(i))
			ans++;
	}
	cout << ans;
}
```

#### 树上差分

```cpp
int cf[500005], dep[500005], fa[500005][25], N, K, ans;
vector<int>G[500005];
void dfs(int u, int v) {
	dep[u] = dep[v] + 1;
	fa[u][0] = v;
	for (int i = 1; i <= 20; i++)
		fa[u][i] = fa[fa[u][i - 1]][i - 1];
	for (auto w : G[u])
		if(w != v)
			dfs(w, u);
}
int LCA(int u, int v) {
	if(dep[u] < dep[v])
		swap(u, v);
	for (int i = 20; i >= 0; i--)
		if(dep[u] - (1 << i) >= dep[v])
			u = fa[u][i];
	if (u == v)
		return u;
	for (int i = 20; i >= 0; i--)
		if(fa[u][i] != fa[v][i])
			u = fa[u][i], v = fa[v][i];
	return fa[u][0];
}
void dfs2(int u, int v) {
	for (auto r : G[u]) {
		if(r != v) 
		{
			dfs2(r, u);
			cf[u] += cf[r];
		}
	}
	ans = max(ans, cf[u]);
} 
int main(){
	cin >> N >> K;
	for (int i = 1, x, y; i < N; i++) {
		cin >> x >> y;
		G[x].push_back(y);
		G[y].push_back(x);
	}
	dfs(1, -1);
	while(K--){
		int s, t;
		cin >> s >> t;
		cf[s]++;
		cf[t]++;
		int u = LCA(s, t); 
		cf[u]--;
		cf[fa[u][0]]--;
	}
	dfs2(1, -1);
	cout << ans; 
}
```

#### 轻重链剖分

```cpp
const int N  =  1e5  +  1;
int n, m, r, a[N], dfn[N], L[N << 2], R[N << 2];
long long p, sum[N << 2], lazy[N << 2];
int fa[N], dep[N], sz[N], son[N], top[N];
vector<int> G[N], wt;
void dfs1(int x) {
	dep[x] = dep[fa[x]] + 1;
	sz[x] = 1;
	for (int u : G[x]) {
		if (u == fa[x])
			continue;
		fa[u] = x;
		dfs1(u);
		sz[x] += sz[u];
		if (sz[u] > sz[son[x]])
			son[x] = u;
	}
}
void dfs2(int x) {
	dfn[x] = wt.size();
	wt.push_back(x);
	if (son[x]) {
		top[son[x]] = top[x];
		dfs2(son[x]);
		for (int u : G[x]) {
			if (u == fa[x] || u == son[x])
				continue;
			top[u] = u;
			dfs2(u);
		}
	}
}
void pushup(int u) {
	sum[u] = (sum[2 * u] + sum[2 * u + 1]) % p;
}
void build(int u, int l, int r) {
	L[u] = l, R[u] = r;
	if (l == r)
		sum[u] = a[wt[l]];
	else {
		int mid = (l + r) >> 1;
		build(2 * u, l, mid);
		build(2 * u + 1, mid + 1, r);
		pushup(u);
	}
}
void maketag(int u, long long x) {
	(lazy[u] += x) %= p;
	(sum[u] += x * (R[u] - L[u] + 1)) %= p;
}
void pushdown(int u) {
	if (lazy[u]) {
		maketag(2 * u, lazy[u]);
		maketag(2 * u + 1, lazy[u]);
		lazy[u] = 0;
	}
}
void Update(int u, int l, int r, long long x) {
	if (l <= L[u] && R[u] <= r)
		maketag(u, x);
	else if (L[u] <= r && l <= R[u]) {
		pushdown(u);
		Update(2 * u, l, r, x);
		Update(2 * u + 1, l, r, x);
		pushup(u);
	}
}
long long Query(int u, int l, int r) {
	if (l <= L[u] && R[u] <= r)
		return sum[u] % p;
	if (L[u] > r || R[u] < l)
		return 0;
	pushdown(u);
	return (Query(2 * u, l, r) + Query(2 * u + 1, l, r)) % p;
}
int main() {
	ios::sync_with_stdio(0), cin.tie(0), cout.tie(0);
	cin >> n >> m >> r >> p;
	for (int i = 1; i <= n; i++)
		cin >> a[i];
	for (int i = 1, u, v; i < n; i++) {
		cin >> u >> v;
		G[u].push_back(v), G[v].push_back(u);
	}
	dfs1(r);
	wt.push_back(0);
	top[r] = r;
	dfs2(r);
	build(1, 1, n);
	for (short opt; m--;) {
		cin >> opt;
		if (opt == 1) {
			int x, y, z;
			cin >> x >> y >> z;
			z %= p;
			while (top[x] != top[y]) {
				if (dep[top[x]] < dep[top[y]])
					swap(x, y);
				Update(1, dfn[top[x]], dfn[x], z);
				x = fa[top[x]];
			}
			if (dep[x] > dep[y])
				swap(x, y);
			Update(1, dfn[x], dfn[y], z);
		} else if (opt == 2) {
			int x, y;
			cin >> x >> y;
			long long ans = 0;
			while(top[x] != top[y]) {
				if (dep[top[x]] < dep[top[y]])
					swap(x, y);
				(ans += Query(1, dfn[top[x]], dfn[x])) %= p;
				x = fa[top[x]];
			}
			if (dep[x] > dep[y])
				swap(x, y);
			cout << (ans + Query(1, dfn[x], dfn[y])) % p << '\n';
		} else if (opt == 3) {
			int x, z;
			cin >> x >> z;
			z %= p;
			Update(1, dfn[x], dfn[x] + sz[x] - 1, z);
		} else if (opt == 4) {
			int x;
			cin >> x;
			cout << Query(1, dfn[x], dfn[x] + sz[x] - 1) % p << '\n';
		}
	}
	return 0;
}
```

#### 单调栈

```cpp
int a[100005], left[100005], right[100005];
int stk[100005], top;
void monotonic_stack(int n) {
    top = 0;
    for (int i = 1; i <= n; i++) {
        while (top && a[stk[top]] >= a[i]) top--;
        left[i] = top ? stk[top] : -1;
        stk[++top] = i;
    }
    top = 0;
    for (int i = n; i >= 1; i--) {
        while (top && a[stk[top]] >= a[i]) top--;
        right[i] = top ? stk[top] : n;
        stk[++top] = i;
    }
}
```



#### 单调队列

```cpp
int n, k, a[1000005];
deque<int>q;
int main() {
	cin >> n >> k;
	for (int i = 1; i <= n; i ++)
		cin >> a[i];
	for (int i = 1; i <= n; i ++) {
		while (!q.empty() && q.front() <= i - k)
			q.pop_front();
		while(!q.empty() && a[i] <= a[q.back()])
			q.pop_back();
		q.push_back(i);
		if(i >= k)
			cout << a[q.front()] << " ";
	}
	puts("");
	q.clear();
	for (int i = 1; i <= n; i ++) {
		while (!q.empty() && q.front() <= i - k)
			q.pop_front();
		while(!q.empty() && a[i] >= a[q.back()])
			q.pop_back();
		q.push_back(i);
		if(i >= k)
			cout << a[q.front()] << " ";
	}
}
```

#### KMP

```cpp
class String : public string {
		void __calc_nxt(vector<int>&vec) {
			vec[0] = -1;
			int k = -1;
			for (int j = 1; j < (*this).length(); j++) {
				while(k != -1 && (*this)[k + 1] != (*this)[j])
					k = vec[k];
				if ((*this)[k + 1] == (*this)[j])
					k++;
				vec[j] = k;
			}
		}
	public:
		void find(String s2, vector<int>&fnd, vector<int>&nxt) {
			nxt.clear();
			nxt.resize(s2.length());
			s2.__calc_nxt(nxt);
			int k = -1;
			for (int i = 0; i < (*this).length(); i++) {
				while (k != -1 && s2[k + 1] != (*this)[i])
					k = nxt[k];
				if (s2[k + 1] == (*this)[i])
					k++;
				if (k == s2.length() - 1) {
					i = i - (s2.length() - 1);
					fnd.push_back(i + 1);
					k = -1;
				}
			}
		}
};
String s1, s2;
int main() {
	cin >> s1 >> s2;
	vector<int>fnd, nxt;
	s1.find(s2, fnd, nxt);
	for (auto e : fnd)
		cout << e << endl;
	for (auto e : nxt)
		cout << e + 1 << " ";
}
```

#### Manacher

```cpp
class ManacherString : public string {
	public:
		void Getp(vector<int>& p){
			string t = "#";
			for (auto c : (*this))
				t += c, t += '#';
			int M = 0, R = 0;
			p.resize(t.length());
			for (int i = 1; i < t.length(); i++) {
				if (i < R)
					p[i] = min(R - i, p[2 * M - i]);
				while (i - p[i] - 1 >= 0 && i + p[i] + 1 < t.length() && t[i - p[i] - 1] == t[i + p[i] + 1])
					p[i]++;
				if (i + p[i] > R) {
					M = i;
					R = i + p[i];
				}
			}	
		} 
}; 
int main(){
	ManacherString s;
	vector<int> vec;
	cin >> s;
	s.Getp(vec);
	cout << *max_element(vec.begin(), vec.end());
}
```

#### Trie

````cpp
class Trie {
		vector<bool> _end;
		vector<vector<int>> ch;
		bool ERR;
		char base;
		int chset;
	public:
		Trie(int _chset, char bs) : ERR(false), base(bs), chset(_chset) {
			_end.push_back(false);
			ch.emplace_back(_chset, -1);
		};
		bool check() {
			return !ERR;
		}
		void insert(string x) {
			int now = 0; 
			for (int c : x) {
				c -= base;
				if(_end[now]) 
					ERR = true;
				if(ch[now][c] == -1) {
					_end.push_back(false);
					ch.emplace_back(chset, -1);
					ch[now][c] = ch.size() - 1;
				}
				now = ch[now][c];
			}
			for (int i = 0; i < chset; i++)
				if(ch[now][i] != -1) {
					ERR = true;
					break;
				}
			if(_end[now])
				ERR = true;
			_end[now] = true;
		}
};
````

