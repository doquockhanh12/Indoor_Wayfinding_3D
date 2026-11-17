# Indoor Wayfinding V1.0 — greenfield contract

Source of authority: SPEC_SOURCE.txt, snapshot from the owner's Google Doc on 2026-11-17. Sections 1–9 take precedence over historical section 11. No V4.1 code/database/modules are imported or copied.

One Django application, SQLite ORM, Python GIS services using Shapely and direct read-only GeoPackage/WKB parsing, browser ES modules with locally installed Three.js. Source Final Map stays immutable. XY source maps to Three.js (x,height,-y); minimap uses (x,-y). Heights illustrative, distances relative unless explicitly calibrated.

Ownership: backend agent owns config/, accounts/, wayfinding/ (except gis/), manage.py, migrations and backend tests. GIS agent owns wayfinding/gis/, scripts/source_audit.py, scripts/prepare_demo.py, data/, GIS tests and source/connector reports. Frontend agent owns templates/, static/, package.json and frontend tests. Root owns integration, QA/traceability, environment/dependencies, README and final review.

HTTP JSON contract (same-origin session + CSRF; error {error,details?}):
- GET /api/auth/session -> {authenticated,role,username,csrfToken}; POST /api/auth/login {username,password}; POST logout/password/forgot/reset.
- /api/owner/admins GET/POST; /api/owner/admins/<id> PATCH/DELETE; POST .../reset. SUPERADMIN only. In demo invite URL returned once to owner if SMTP unavailable; never log tokens.
- /api/admin/buildings GET/POST {name}; /api/admin/buildings/<id>/floors GET; /api/admin/buildings/<id>/imports POST multipart files[] plus optional mapping JSON -> per-file drafts/reports.
- /api/admin/versions/<id> GET preview; POST .../publish, .../rollback. Strict published version changes atomic. Demo validation status explicit; never publish invalid geometry or invent connectors.
- /api/admin/buildings/<id>/features GET ?floor=; PATCH /api/admin/buildings/<id>/labels/<feature_id> {floor,name}; DELETE restores source label.
- /api/admin/buildings/<id>/checkpoints GET/POST {floor,name,x,y,feature_id?,active,verified:false}; PATCH/DELETE /api/admin/checkpoints/<id>; GET .../qr returns SVG.
- /api/public/buildings GET; /api/public/buildings/<id>/floors GET; /api/public/buildings/<id>/floors/<code> GET GeoJSON features + version + units + bounds; /api/public/buildings/<id>/search GET ?q=; /api/public/buildings/<id>/checkpoints GET active only; /api/public/checkpoints/<id> GET validates active.
- POST /api/public/routes {building_id,checkpoint_id,target_floor,target_feature_id,cart}; GET /api/public/routes/<id> (stale flag/current labels).
- public route -> {id,segments:[{floor,points:[[x,y]],connector?}],steps:[{floor,x,y,type,instruction,connector?}],distance,units,unverified,map_versions,checkpoint_revision}. No actual GPS claims. SUPERADMIN denied GIS public API too per explicit role boundary.

GIS Python contract (pure services, no Django dependency): parse_floor_filename(filename)->str; floor_summary(codes)->dict; import_floor(path,filename=None,mapping=None)->{floor,features:GeoJSON feature list,validation:{errors,warnings},bounds,units,source_hash}; build_graph(features)->serializable graph; route_floor(features,start,end)->list of XY; validate_point(features,point)->bool. Raise ValueError with actionable detail. Source roles retained in feature properties; id/name/role normalized. Backend coordinates multi-floor route only via explicit connector mapping; GIS agent supplies routing API and documented mapping evidence, no nearest-floor joins.

Acceptance state is NOT_RUN until evidence. Source-defined connector identity can support DEMO mapping; direction/public accessibility/real QR/door/metres remain UNVERIFIED. Missing valid connector is BLOCKED, not a reason to reduce eight-floor scope.
