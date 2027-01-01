// Step 2 of the fall of the great hall: the blows, the weight and the rest (Bullet, libbullet-dev).
//   g++ -O2 -o fall fall.cpp -I/usr/include/bullet -lBulletDynamics -lBulletCollision -lLinearMath && ./fall pieces.txt moves.bin [pictures]
// Everything stands still at first. The near corner gives way; then a chunk goes when what carries it has gone (carried()), or when it is struck hard enough. The marble storey is one
// heavy thing that tips over the lost corner. A chunk that strikes breaks into lumps, a lump into stones. Nothing is pushed about by hand but the pillars, which buckle outward a little.
// moves.bin: for every picture and piece x y z of its middle and a quaternion (7 floats). blows.txt: time, place, strength of every heavy blow (for the dust and the sound).
#include <btBulletDynamicsCommon.h>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <map>
#include <set>
#include <algorithm>
#include <random>
#include <cmath>
using namespace std; typedef btVector3 V;
struct Piece { int still, chunk, lump, what, cloth; vector<V> h; V c, lo, hi; btScalar vol; int body = -1; btTransform in; btConvexHullShape* s = 0; };
struct Body { btRigidBody* b = 0; vector<int> p; int level; /* 0 the storey, 1 chunk, 2 lump, 3 stone */ bool fixed; int chunk = -1; double born = 0, hit = 0; V dir = V(0, 0, 0); bool dead = false; btCompoundShape* cs = 0; btScalar mass = 1; };
vector<Piece> P; vector<Body> B; btDiscreteDynamicsWorld* W; mt19937 R(11); double U(double a, double b) { return a + (b - a) * uniform_real_distribution<double>()(R); }
const double G = 8.4, DT = 1. / 240; enum { GROUND = 1, BIG = 2, SMALL = 4, HEAVY = 8 };
int make(vector<int> ids, int level, bool fixed, V v = V(0, 0, 0), V w = V(0, 0, 0), V about = V(0, 0, 0), double now = 0) {
  Body q; q.level = level; q.fixed = fixed; q.p = ids; q.born = now; q.chunk = P[ids[0]].chunk; btScalar m = 0; V c(0, 0, 0); bool cloth = true; int dome = 0;
  vector<btTransform> T; for (int i : ids) T.push_back(P[i].body >= 0 ? B[P[i].body].b->getWorldTransform() * P[i].in : btTransform(btQuaternion::getIdentity(), P[i].c));
  for (size_t k = 0; k < ids.size(); k++) { m += P[ids[k]].vol; c += T[k].getOrigin() * P[ids[k]].vol; cloth &= P[ids[k]].cloth == 1; dome += P[ids[k]].what == 1 || P[ids[k]].what == 5; } c /= m; q.mass = m;
  btTransform at(btQuaternion::getIdentity(), c), back = at.inverse(); q.cs = new btCompoundShape(ids.size() > 4);
  for (size_t k = 0; k < ids.size(); k++) { btTransform l = back * T[k]; P[ids[k]].in = l; q.cs->addChildShape(l, P[ids[k]].s); }
  q.cs->setMargin(.004); V I(0, 0, 0); if (!fixed) { q.cs->calculateLocalInertia(m, I); btScalar f = m * .0012; I.setMax(V(f, f, f)); }
  btRigidBody::btRigidBodyConstructionInfo ci(fixed ? 0 : m, new btDefaultMotionState(at), q.cs, I); ci.m_friction = .48; ci.m_restitution = .12; ci.m_linearDamping = cloth ? .80 : .01; ci.m_angularDamping = cloth ? .7 : .06; ci.m_rollingFriction = dome ? .004 : .012;
  q.b = new btRigidBody(ci); int id = B.size(); q.b->setUserIndex(id); q.b->setActivationState(DISABLE_DEACTIVATION); bool tiny = m < .00035;
  if (!fixed) { q.b->setLinearVelocity(v + w.cross(c - about)); q.b->setAngularVelocity(w); q.b->setCcdMotionThreshold(.05); q.b->setCcdSweptSphereRadius(.015); }
  /* the storey crushes the loose stones under it: it only feels what stands */ bool hv = !fixed && level == 0; W->addRigidBody(q.b, fixed ? GROUND : hv ? HEAVY : tiny ? SMALL : BIG, fixed ? BIG | SMALL | HEAVY : tiny || hv ? GROUND : GROUND | BIG); if (!fixed) q.b->setGravity(V(0, 0, -G)); for (int i : ids) P[i].body = id; B.push_back(q); return id; }
void gone(int id) { W->removeRigidBody(B[id].b); B[id].dead = true; }
vector<vector<int>> C; vector<char> loose, upper; vector<V> cm, cl, ch; vector<btScalar> cv;      // chunks: pieces, whether they have gone, the storey, middle and box, weight
void release(int c, double now, V kick = V(0, 0, 0), V spin = V(0, 0, 0)) { if (loose[c]) return; loose[c] = 1; int old = P[C[c][0]].body; vector<int> ids = C[c]; int n = make(ids, 1, false, kick, spin, cm[c], now); (void)n; gone(old); }
void split(int id, double now) { Body q = B[id]; map<int, vector<int>> by; for (int i : q.p) by[q.level == 0 ? P[i].chunk : q.level == 1 ? P[i].lump : i].push_back(i);
  V v = q.b->getLinearVelocity(), w = q.b->getAngularVelocity(), o = q.b->getWorldTransform().getOrigin(); W->removeRigidBody(q.b);
  for (auto& k : by) { btScalar s = q.level == 0 ? .05 : .22; V j(U(-s, s), U(-s, s), U(-s, s) * .6); V l = w; int n = make(k.second, q.level + 1, false, v * (q.level ? .97 : 1) + j, l, o, now); if (q.level) B[n].b->setAngularVelocity(w + V(U(-2, 2), U(-2, 2), U(-2, 2))); }
  B[id].dead = true; }
int main(int n_, char** a) {
  FILE* f = fopen(a[1], "r"); int N, nC, nL; if (fscanf(f, "%d %d %d", &N, &nC, &nL) != 3) return 1; int F = n_ > 3 ? atoi(a[3]) : 134; P.resize(N); C.resize(nC);
  for (int i = 0; i < N; i++) { Piece& p = P[i]; int k; if (fscanf(f, "%d %d %d %d %d %d", &p.still, &p.chunk, &p.lump, &p.what, &p.cloth, &k) != 6) return 1; p.lo = V(9, 9, 9); p.hi = -p.lo; for (int j = 0; j < k; j++) { float x, y, z; if (fscanf(f, "%f %f %f", &x, &y, &z) != 3) return 1; V v(x, y, z); p.h.push_back(v); p.lo.setMin(v); p.hi.setMax(v); } p.c = (p.lo + p.hi) / 2; V e = p.hi - p.lo; e.setMax(V(.012, .012, .012)); p.vol = e.x() * e.y() * e.z() * .6 * (p.cloth ? .1 : 1);
    p.s = new btConvexHullShape(); for (V& v : p.h) p.s->addPoint((v - p.c) * (p.still ? .95 : .76), false); p.s->recalcLocalAabb(); p.s->setMargin(.004); if (!p.still) C[p.chunk].push_back(i); }
  fclose(f); auto* cc = new btDefaultCollisionConfiguration(); auto* di = new btCollisionDispatcher(cc); W = new btDiscreteDynamicsWorld(di, new btDbvtBroadphase(), new btSequentialImpulseConstraintSolver(), cc); W->setGravity(V(0, 0, -G));
  auto& si = W->getSolverInfo(); si.m_splitImpulse = true; si.m_splitImpulsePenetrationThreshold = -.002; si.m_numIterations = 10; si.m_erp2 = .12;
  { auto* g = new btRigidBody(0, 0, new btStaticPlaneShape(V(0, 0, 1), 0)); g->setFriction(.8); g->setUserIndex(-1); W->addRigidBody(g, GROUND, BIG | SMALL | HEAVY); }
  vector<int> st; for (int i = 0; i < N; i++) if (P[i].still) st.push_back(i); B.reserve(40000); make(st, 1, true);
  cm.resize(nC); cl.resize(nC); ch.resize(nC); cv.resize(nC); loose.assign(nC, 0); upper.assign(nC, 0); vector<int> sto;
  for (int c = 0; c < nC; c++) { cl[c] = V(9, 9, 9); ch[c] = -cl[c]; cm[c] = V(0, 0, 0); cv[c] = 0; for (int i : C[c]) { cl[c].setMin(P[i].lo); ch[c].setMax(P[i].hi); cm[c] += P[i].c * P[i].vol; cv[c] += P[i].vol; } cm[c] /= cv[c]; if (cm[c].z() > 2.14 && fabs(cm[c].x()) < 1.25 && cm[c].y() > .60) { upper[c] = 1; sto.insert(sto.end(), C[c].begin(), C[c].end()); } else make(C[c], 1, true); }
  int storey = make(sto, 0, true); double stv = 0; for (int i : sto) stv += P[i].vol; printf("storey %zu pieces, %.2f\n", sto.size(), stv);
  // who touches whom, for carried()
  vector<vector<int>> nb(nC); vector<char> foot(nC, 0); for (int c = 0; c < nC; c++) { double t = cm[c].y() > 0 && fabs(cm[c].x()) < 1.9 ? .74 : .42; foot[c] = cl[c].z() < t; for (int d = 0; d < nC; d++) if (d != c) { const double e = .03; bool t2 = true; for (int k = 0; k < 3; k++) t2 &= cl[c][k] < ch[d][k] + e && cl[d][k] < ch[c][k] + e; if (!t2) continue; bool near = false; for (int i : C[c]) { for (int j : C[d]) { bool q = true; for (int k = 0; k < 3 && q; k++) q = P[i].lo[k] < P[j].hi[k] + .02 && P[j].lo[k] < P[i].hi[k] + .02; if (q) { near = true; break; } } if (near) break; } if (near) nb[c].push_back(d); } }
  auto isWing = [&](int c) { return fabs(cm[c].x()) > 1.95 || cm[c].y() < -.9; }; vector<double> due(nC, 1e9); FILE* out = fopen(a[2], "wb"); FILE* bl = fopen("blows.txt", "w"); bool tipped = false, shed[2] = {false, false}; const V K(1.45, .30, 1.3); auto S = [](V p) { return (p.x() - (p.y() - 1.6)) * .7071; };      // S: how far towards the near corner, 0 in the middle of the storey
  for (int c = 0; c < nC; c++) { if (upper[c]) continue; double d = V(cm[c].x() - K.x(), cm[c].y() - K.y(), 0).length(); int w = P[C[c][0]].what; 
    double s = S(cm[c]); bool post = w == 2;
    if (!isWing(c)) due[c] = s > -.42 ? (post ? .04 : .07) + max(0., 1.85 - s) * .105 + U(0, .04) : .86 + (-.42 - s) * .12 + U(0, .10) + (post ? 0 : .04);      // the near half first; the storey turns over the walls behind it, then they go too
    else if (cm[c].x() > 1.95 && cm[c].y() > -2.6) due[c] = .80 + (.95 - cm[c].y()) * .17 + U(0, .08) + (w == 2 ? 0 : .05);      // the right wing goes from the hall outward, if nothing has struck it before
    else if (cm[c].x() < -1.95 && cm[c].y() > -.55) due[c] = 1.15 + (.95 - cm[c].y()) * .30 + U(0, .08); }
  int sub = lround(1 / DT / 60); double now = 0; vector<float> row(N * 7);
  for (int k = 0; k < F; k++) {
    for (int i = 0; i < N; i++) { btTransform t = B[P[i].body].b->getWorldTransform() * P[i].in; btQuaternion q = t.getRotation(); float* r = &row[i * 7]; for (int j = 0; j < 3; j++) r[j] = t.getOrigin()[j]; r[3] = q.w(); r[4] = q.x(); r[5] = q.y(); r[6] = q.z(); } fwrite(row.data(), 4, row.size(), out);
    int alive = 0; for (auto& q : B) alive += !q.dead && !q.fixed; if (k % 6 == 0) { int l = 0; for (char c : loose) l += c; printf("%3d t %.2f loose chunks %d moving %d\n", k, now, l, alive); fflush(stdout); }
    for (int s = 0; s < sub; s++) { now += DT;
      for (int c = 0; c < nC; c++) if (!loose[c] && !upper[c] && now >= due[c]) { V kick(0, 0, 0), spin(0, 0, 0); if (P[C[c][0]].what == 2) { V o(cm[c].x() > 1.2 && cm[c].y() > .4 ? 1 : 0, cm[c].y() < .4 ? -1 : 0, 0); if (isWing(c)) o = V(cm[c].x() > 0 ? 1 : -1, 0, 0); bool low = cl[c].z() < .8; kick = o * .55; spin = V(0, 0, 1).cross(o) * (low ? 2.2 : -2.2); } if (!isWing(c) && S(cm[c]) < -.42) { double h = max(0., cm[c].z() - .5); kick += V(.72, -.72, 0) * h * 1.45 + V(U(-.5, .5), U(-.5, .5), -.8); spin += V(1, 1, 0) * 1.1; } /* the far walls lean after the storey that pulled at them, and crumble: the heap stays low */ bool far = !isWing(c) && S(cm[c]) < -.42; release(c, now, kick, spin); if (far) { int n = B.size() - 1; if (P[C[c][0]].what != 3) split(n, now); } }
      if (!tipped && now > .20) { tipped = true; vector<int> ids = sto; int old = storey; V piv(-.3, 1.9, 2.1); storey = make(ids, 0, false, V(0, 0, 0), V(1, 1, 0) * 1.05, piv, now); gone(old); for (int c = 0; c < nC; c++) if (upper[c]) loose[c] = 1; }
      W->stepSimulation(DT, 0);
      int m = di->getNumManifolds(); for (int i = 0; i < m; i++) { btPersistentManifold* q = di->getManifoldByIndexInternal(i); btScalar J = 0; V p(0, 0, 0), nr(0, 0, 0); int nc = q->getNumContacts(); for (int j = 0; j < nc; j++) { J += q->getContactPoint(j).getAppliedImpulse(); p += q->getContactPoint(j).getPositionWorldOnB(); nr += q->getContactPoint(j).m_normalWorldOnB; } if (!nc || J <= 0) continue; p /= nc; int x = q->getBody0()->getUserIndex(), y = q->getBody1()->getUserIndex(); if (x == storey || y == storey) { int o = x == storey ? y : x; if (o > 0 && !isWing(B[o].chunk)) continue; /* the walls it turns over */ } if (x >= 0) { B[x].hit += J; B[x].dir += nr * J; } if (y >= 0) { B[y].hit += J; B[y].dir -= nr * J; } if (J > .004) fprintf(bl, "%.4f %.3f %.3f %.3f %.5f\n", now, p.x(), p.y(), p.z(), J); }
      if (tipped && !B[storey].dead) { /* what stands on top tears off as it tips: first the great dome, then the open pavilion */
        double tilt = acos(min(1., (double)B[storey].b->getWorldTransform().getBasis().getColumn(2).z())); for (int st = 0; st < 2; st++) if (!shed[st] && tilt > (st ? .66 : .46)) { shed[st] = true; Body q = B[storey]; V v = q.b->getLinearVelocity(), w = q.b->getAngularVelocity(), o = q.b->getWorldTransform().getOrigin(); vector<int> stay; map<int, vector<int>> off; for (int i : q.p) { int c = P[i].chunk; if (cm[c].z() > (st ? 3.2 : 4.0)) off[c].push_back(i); else stay.push_back(i); } W->removeRigidBody(q.b); B[storey].dead = true; for (auto& k : off) make(k.second, 1, false, v, w * .9, o, now); storey = make(stay, 0, false, v, w, o, now); B[storey].born = 0; printf("tears off %d at %.3f: %zu\n", st, now, off.size()); } }
      int nb0 = B.size(); for (int i = 1; i < nb0; i++) { Body& q = B[i]; if (q.dead) continue; double j = q.hit / q.mass; V d = q.dir; q.hit = 0; q.dir = V(0, 0, 0); if (q.fixed) { if (i == storey || q.p.empty()) continue; int c = q.chunk; if (now > .25 && j > (isWing(c) ? (cm[c].x() < 0 ? 2.6 : 1.0) : 1.4)) { V kick = d.length() > 0 ? d.normalized() * min(1.2, j * .5) : V(0, 0, 0); release(c, now, kick); } continue; }
        double age = now - q.born; if (q.level == 0) { if (j > .25 && age > .2) { split(i, now); printf("the storey breaks at %.3f\n", now); } continue; } if (q.p.size() < 2 || age < .03) continue; int w = P[q.p[0]].what; double lim = q.level == 1 ? (w == 1 || w == 3 ? 1.5 : .9) : (w == 1 || w == 5 ? 2.6 : 1.5); if (j > lim) split(i, now); }
    } }
  fclose(out); fclose(bl); printf("bodies made %zu\n", B.size()); }
