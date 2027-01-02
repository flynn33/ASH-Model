# Why the Kylver comparisons hold

[Results and replay](positions.md) · [Exact inputs and outputs of the comparison](positions.json) · [Endpoint model](bounds-math.md)

**ARG-01 · 2 January 2027 · Development calculation**

The positions, intervals and examples were available during method development. This is an exploratory reanalysis. Numerical searches helped locate possible matches. The conclusions below use rational inequalities, exact equalities and two symbolic square roots. No floating-point tolerance decides a result.

## Sets being compared

Write $P_r$ for the set of score pairs attainable by reading $r$ under the [existing rules](bounds-plan.md). Every displaced endpoint stays in its closed disk, and each run has positive length. Explicit common endpoints at confirmed junctions move together with the smallest incident radius. For outer bounds, ambiguous endpoints may move separately. For constructions, move all occurrences of a site together. Interior contact markers impose no new incidence constraint.

For position $i$ with eligible readers $R_i$, use $U_i=\bigcup_{r\in R_i}P_r$. A strict gap on at least one axis for **each** cross-reader comparison proves $U_i\cap U_j$ empty. A single point in $P_r\cap P_s$ for $r\in R_i$, $s\in R_j$ proves a collision. The distinct within-position question asks for a point in $\bigcap_{r\in R_i}P_r$ when $|R_i|>1$. Each comparison can use its own placements.

For segment vectors $v_i$, endpoint diameter $L$ and double hull area $A$, use ordered pairs including self-pairs.

$$
S=\sum_{i,j}|\det(v_i,v_j)|,\quad
T=\sum_{i,j}|v_i\cdot v_j|,\quad
D=\frac{S}{S+T},\qquad H=\frac{A}{L^2}.
$$

Scaling coordinates and disk radii by the same positive factor scales $S,T,A,L^2$ by its square. Thus a constructed match survives every such resizing. The enclosures below supplement the [earlier ones](bounds-math.md). Intersect only verified intervals. Trial values use multiples of $1/65536$ with the universal fallback intervals $[0,1/2]$ and $[0,2]$. A failed proof never excludes a placement. The supplemental calculation covers up to six runs, the largest eligible reading here.

## Direction spread

The [quadratic test](../../../../tools/runic/position_contrast.py) proves an upper bound $d$ by checking $(1-d)S-dT\le0$. For a lower bound reverse the sign. Each absolute value is the maximum of the two signed products.

1. For a dot product or determinant of nominal vectors $x,y$ with errors bounded by $r,s$, the change has magnitude at most $r\lVert y\rVert+s\lVert x\rVert+rs$. Here each vector error bound is the sum of its two endpoint radii. Fix the sign only if the original magnitude strictly exceeds this limit, checked by exact squaring.
2. On the positive side of the expression enumerate both choices for every uncertain sign. On the subtracted side any signed sum is a lower bound on the sum of absolute values. Try the nominal signs and, where helpful, omit one uncertain off-diagonal term between runs sharing a site. Retain self-dots and both orders of every pair. For each positive branch one successful lower bound on the subtracted side suffices.
3. Clear denominators and collect the resulting quadratic as $(p+e)^T B(p+e)$ with symmetric $B$, stacked site coordinates $p$ and displacements $e$. For site radii $\rho_i$, try nonnegative multipliers $\lambda_i$ and let $\Lambda$ be block diagonal with blocks $\lambda_i I_2$. Require the following matrix to be positive definite.

$$
\begin{pmatrix}
\Lambda-B & -Bp \\
-p^TB & -p^TBp-\sum_i\lambda_i\rho_i^2
\end{pmatrix}
$$

On $(e,1)$ its value is the negative of the tested quadratic plus $\sum_i\lambda_i(\lVert e_i\rVert^2-\rho_i^2)$. The sum is nonpositive inside the disks, so positivity proves the required inequality. Candidate weights come from the magnitudes of the two-coordinate blocks of $Bp$ divided by the site radii, rounded down then increased by one. Repeat once at the shifted trial point $p+\Lambda^{-1}Bp$. The test uses integer elimination to check every leading principal minor. No optimality assumption is needed. As a bound weakens, previously proved branches stay covered because the actual ratio on each such branch already satisfies the stronger bound.

For **07 versus 24**, the four upper bounds on $D$ for A, B, C and D at 07 have numerators 20797, 20529, 22005 and 21005 over 65536. Reader E at 24 has lower bound $22017/65536$. The largest upper bound remains strictly below the lower bound.

## Hull ratio

The [hull calculation](../../../../tools/runic/position_limits.py) tests $F=A_C-h\lVert p_u-p_v\rVert^2$ after displacements, where $A_C$ is the signed double area of an ordered cycle $C$. Collect the linear terms at each site before taking a norm. An upper bound on their absolute sum is $\sum_i\rho_i\lVert g_i\rVert$ for site gradients $g_i$. Round norms outward by integer square root at a step of the largest radius divided by 65536 in the current coordinates.

**Lower bound.** Try subsets of the nominal hull in cyclic order. Signed triangle and quadrilateral areas cannot exceed true hull area, as shown by the [diagonal argument](bounds-math.md#printed-position-17). For longer cycles certify positive orientation of every ordered triple in that order over the full disks. A successful cycle must satisfy $F\ge0$ against every possible diameter pair. Subtract the linear bound and the quadratic error bound

$$
\sum_{(i,j)\in C}\rho_i\rho_j+h(\rho_u+\rho_v)^2.
$$

**Upper bound.** Choose one nominal longest pair. The displaced diameter is at least its displaced length. Enumerate possible counterclockwise hull cycles without repeating vertices. Discard a directed edge only if some site must lie strictly to its right, proved by the triangle lower bound. A collinear case has zero area. With no provably positive triangle the supplement returns the universal interval.

Expand $F$ at $p+s$ with a trial shift $s$ close to the maximizer of its nominal linear part. The distance remainder is nonpositive. The determinant remainders are bounded above by $\sum_{i\in C}\lVert e_i-s_i\rVert^2$ since $2ab\le a^2+b^2$ and each cycle site meets two edges. Expand those squares, substitute $\lVert e_i\rVert^2\le\rho_i^2$, and combine their linear terms with the gradient before applying the disk bound. Prove $F\le0$ for every surviving cycle.

For **06 versus 22**, the larger of the two 06 hull upper bounds is $12735/16384$. The 22 lower bound is $51373/65536$, leaving a gap of $433/65536$.

## Exact collisions

Each construction checks the original input, every site radius and noncollapse. The latter uses positive projection of each displaced site difference on its original difference. For a parameter in a closed interval the constructed sites are affine. The disks and positive-projection constraints are convex, so it is enough to verify both ends. Write $J(x,y)=(-y,x)$.

### 06 and 24

[Construction](../../../../tools/runic/position_witness.py) · [Independent product and area checks](../../../../tests/runic/test_position_witness.py)

Use the rational chain and diagonal for E24 in the results file. They give $S=43157$, $T=881757/16$, $A=50371/4$ and $L^2=87841/4$. Runs 5 and 6 still intersect in their interiors. Call the resulting scores $d,h$.

For C06 and D06 take $p=(49/2,24)$, $q=(65/2,131/2)$, $w=q-p$ and corner $m=p+tw+hJw$. The tip pair realizes the diameter throughout $0.306\le t\le0.307$ because $h^2+\max(t^2,(1-t)^2)<1$. The outward arm dot product is positive since $h^2>1/4$. Therefore

$$
H=h,\qquad D=\frac{2h}{2h+(1-2t)^2+4h^2},\qquad
t=\frac{1-\sqrt{2h(1-d)/d-4h^2}}2.
$$

Squaring at both rational ends puts this root strictly inside the interval. D06 keeps its two additional sites at $(4p+m)/5$ and $(m+q)/2$. Exact subdivision preserves both values.

### 07 and 09

[Construction](../../../../tools/runic/position_07_09.py) · [Independent checks](../../../../tests/runic/test_position_07_09.py)

The rational C09 endpoints give $d=1654326/7111079$ and $h=1319212/2549893$. At D07 use tips $p=(14.4,24.5)$, $q=(64.6,200.5)$, $v=(14.9,196.1)$ and $u=(x,33.9)$. Solve $\det(u-v,q-p)=h\lVert q-p\rVert^2$ for $x$. For the center $(z,116.3)$ interpolate the determinant sum between $z=40.6$ and $40.7$ to target $S=dT/(1-d)$ with $T=\lVert p+u-q-v\rVert^2$. Direct rational evaluation of both scores at the resulting coordinates verifies the solution independently of the interpolation assumptions.

Measured along crossbar s3 from its first to second endpoint, the intersections with the two supporting lines move from $3/703$ and $1177/1168$ to $60260/753453$ and $621121/674055$. The second moves from beyond the segment to its interior. This witness only establishes equality under the stated endpoint model.

### 10 and 17

[Construction](../../../../tools/runic/position_10_17.py) · [Independent checks](../../../../tests/runic/test_position_10_17.py)

The same rational fork fits E17 and F17. It gives $d=127684/445269$ and $h=55702/193205$. For D10 use the stem from $(27,149/4)$ to $(12451/303,759/4)$ with vector $w$. Center the other segment at $(34,113)$, exactly $303/610$ of the way along the stem, and use vector $v=aw-hJw$.

Throughout $0.162\le a\le0.163$, the other run has length less than half the stem length. Each stem tip lies within three quarters of a stem length of the crossing. By the triangle inequality the stem realizes the diameter. The two runs are the diagonals of their convex quadrilateral, so its double area is $h\lVert w\rVert^2$. The positive dot product gives

$$
H=h,\qquad D=\frac{2h}{2h+(1+a)^2+h^2},\qquad
a=\sqrt{2h(1-d)/d-h^2}-1.
$$

Exact squaring places the root strictly inside the interval. Both the crossing and junction alternatives remain available at the marked center.
