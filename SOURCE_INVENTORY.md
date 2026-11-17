# Source inventory

Source SHA-256: `77e70845d54cc926870bef20921b4c4b2e542cf0af4e4acbe9b36293d1f3bb42`.

Direct read-only GeoPackage extraction. Source coordinates and every ring/hole are preserved exactly. CRS 100000: LOCAL_CS VHM relative image grid, X east/Y north, relative unit. No metre calibration or field verification. Floor order FB,F1–F7 is explicit fixture metadata, not geometry inference.

Normalized role mapping: tenant/event_hall→unit; circulation→corridor; wall/service/well/goods_lift_zone→obstacle; lift_bank/escalator/escape_stair→connector; WC/ATM/information→poi; entrance→access. Source route/connection/approach_route/shared_landing remain auxiliary route features and never extend public circulation. Source-role, evidence, uncertainty and core_id remain in properties.

F1/F4 EGRESS_W shared_landing is separate auxiliary egress context; hidden doorway is not asserted public. F6 CGV internal route lines are retained without routing through the tenant. Escape stairs are candidates, never default public evacuation paths.

## FB — layer FB, floorOrder -1

39 features. Source role counts: `{"tenant": 23, "service": 2, "lift_bank": 3, "entrance": 1, "escape_stair": 1, "wc": 2, "atm": 1, "event_hall": 1, "escalator": 1, "circulation": 1, "wall": 1, "route": 2}`.

| Feature ID | Source role | Name | Geometry |
|---|---|---|---|
| COOPXTRA | tenant | CO.OPXTRA | Polygon |
| SERVICE_N_W | service | Phụ trợ cạnh cửa hầm — giữ chung | Polygon |
| LIFT_B_W | lift_bank | Thang máy B Tây | Polygon |
| LIFT_B_E | lift_bank | Thang máy B Đông | Polygon |
| SERVICE_N_E | service | Phụ trợ Bắc Đông — giữ chung | Polygon |
| ENTRANCE_PARKING | entrance | Cửa hầm nối bãi xe | LineString |
| STAIR_NE | escape_stair | Thoát hiểm Đông Bắc | Polygon |
| WC_E | wc | WC Đông / em bé / hỗ trợ | Polygon |
| LIFT_A | lift_bank | Thang máy A | Polygon |
| WC_S | wc | WC Nam / em bé / hỗ trợ | Polygon |
| ATM | atm | ATM | Point |
| LONG_MONACO | tenant | LONG MONACO | Polygon |
| YU_TANG | tenant | YU TANG | Polygon |
| JOLLIBEE | tenant | JOLLIBEE | Polygon |
| LOTTERIA | tenant | LOTTERIA | Polygon |
| DREAM_KIDS | tenant | DREAM KIDS | Polygon |
| BANTIANYAO | tenant | BANTIANYAO | Polygon |
| PHUC_LONG_7A | tenant | PHÚC LONG FM-7A | Polygon |
| SPICY_M14 | tenant | SPICY BOX M-14 | Polygon |
| GIABAO | tenant | GIA BẢO JEWELRY | Polygon |
| BAOTIN12 | tenant | BẢO TÍN MẠNH HẢI M-12 | Polygon |
| PNJ | tenant | PNJ M-11A | Polygon |
| BAOTIN11 | tenant | BẢO TÍN MẠNH HẢI M-11B | Polygon |
| DEGREE8 | tenant | 7 DEGREE M-08 | Polygon |
| DEGREE9 | tenant | 7 DEGREE M-09 | Polygon |
| SJC | tenant | SJC | Polygon |
| SPICY_FM | tenant | SPICY BOX FM-15/FM-16 | Polygon |
| BREADTALK | tenant | BREADTALK | Polygon |
| MIXUE | tenant | MIXUE | Polygon |
| TOCOTOCO | tenant | TOCO TOCO | Polygon |
| BREADPAPA | tenant | BREAD PAPA | Polygon |
| ORIGANI | tenant | ORIGANI | Polygon |
| EVENT_HALL | event_hall | EVENT HALL | Polygon |
| PHUC_LONG_7B | tenant | PHÚC LONG FM-7B | Polygon |
| ESC_A | escalator | Thang cuốn A | Polygon |
| CIRCULATION | circulation | Lối đi và sảnh chung | Polygon |
| EXTERIOR_WALL | wall | Biên trong nhà | LineString |
| ROUTE_WC_E | route | WC Đông ra sảnh | LineString |
| ROUTE_STAIR_NE | route | Lối WC Đông–thoát hiểm Đông Bắc | LineString |

Checkpoint candidates (all inactive, UNVERIFIED): `LIFT_B_W` (SOURCE_BOUNDARY_CANDIDATE), `LIFT_B_E` (SOURCE_BOUNDARY_CANDIDATE), `ENTRANCE_PARKING` (SOURCE_BOUNDARY_CANDIDATE), `STAIR_NE` (SOURCE_BOUNDARY_CANDIDATE), `LIFT_A` (SOURCE_BOUNDARY_CANDIDATE), `ESC_A` (SOURCE_BOUNDARY_CANDIDATE).

## F1 — layer F1, floorOrder 0

56 features. Source role counts: `{"goods_lift_zone": 1, "service": 3, "escape_stair": 5, "wc": 2, "tenant": 28, "lift_bank": 3, "well": 1, "escalator": 3, "entrance": 4, "information": 1, "circulation": 1, "wall": 1, "approach_route": 1, "shared_landing": 1, "route": 1}`.

| Feature ID | Source role | Name | Geometry |
|---|---|---|---|
| GOODS_N | goods_lift_zone | Cụm thang hàng phía Bắc | Polygon |
| SERVICE_N_W | service | Khối phụ trợ Bắc Tây — giữ chung | Polygon |
| STAIR_N | escape_stair | Thang thoát hiểm Bắc | Polygon |
| SERVICE_N_E | service | Khối phụ trợ Bắc — giữ chung | Polygon |
| STAIR_W | escape_stair | Thang thoát hiểm Tây | Polygon |
| WC_W | wc | WC / phòng em bé / hỗ trợ xe lăn — Tây | Polygon |
| F1_shop_15 | tenant | UNIQLO | Polygon |
| F1_shop_16 | tenant | CHAGEE | Polygon |
| F1_shop_23 | tenant | BEAUTY BOX | Polygon |
| F1_shop_22 | tenant | ADIDAS | Polygon |
| F1_shop_17 | tenant | ELISE | Polygon |
| F1_shop_18 | tenant | ĐÔNG HẢI | Polygon |
| F1_shop_21 | tenant | PAZZION | Polygon |
| F1_shop_26 | tenant | LỘC PHÚC | Polygon |
| F1_shop_29 | tenant | PNJ | Polygon |
| STAIR_NE | escape_stair | Thang thoát hiểm Đông Bắc | Polygon |
| SERVICE_E | service | Dải phụ trợ Đông — giữ chung | Polygon |
| WC_E | wc | WC / phòng em bé / hỗ trợ xe lăn — Đông | Polygon |
| LIFT_A | lift_bank | Cụm thang máy A | Polygon |
| F1_shop_1 | tenant | PUBLIC BANK | Polygon |
| F1_shop_2 | tenant | STARBUCKS COFFEE | Polygon |
| STAIR_SW | escape_stair | Thang thoát hiểm trước Tây | Polygon |
| F1_shop_7 | tenant | MUJOSH | Polygon |
| F1_shop_8 | tenant | PEDRO | Polygon |
| F1_shop_5 | tenant | ECCO | Polygon |
| F1_shop_6 | tenant | FUTURE WORLD | Polygon |
| F1_shop_9 | tenant | NIKE | Polygon |
| F1_shop_11 | tenant | CHARLES & KEITH | Polygon |
| F1_shop_3 | tenant | LEVI’S | Polygon |
| F1_shop_4 | tenant | THE COFFEE HOUSE | Polygon |
| F1_shop_12 | tenant | BIRKENSTOCK | Polygon |
| F1_shop_13 | tenant | ALDO | Polygon |
| F1_shop_14 | tenant | HIGHLANDS COFFEE | Polygon |
| STAIR_SE | escape_stair | Thang thoát hiểm trước Đông | Polygon |
| F1_shop_19 | tenant | CASIO | Polygon |
| F1_shop_20 | tenant | TITAN / DANIEL WELLINGTON | Polygon |
| F1_shop_24 | tenant | STYLE BY PNJ | Polygon |
| F1_shop_25 | tenant | TÂN TÂN WATCH | Polygon |
| F1_shop_27 | tenant | SKY WATCH | Polygon |
| F1_shop_28 | tenant | THẾ GIỚI KIM CƯƠNG | Polygon |
| WELL_A_E | well | Giếng thang cuốn A Đông | Polygon |
| ESC_B | escalator | Thang cuốn B | Polygon |
| ESC_A_W | escalator | Thang cuốn A Tây | Polygon |
| ESC_A_E | escalator | Thang cuốn A Đông | Polygon |
| DOOR_SW | entrance | Cửa trước Tây | LineString |
| DOOR_SE | entrance | Cửa trước Đông | LineString |
| DOOR_E | entrance | Cửa nối khu xe Đông | LineString |
| DOOR_N_SERVICE | entrance | Cửa/kết nối khu nhập hàng | LineString |
| INFO | information | Quầy thông tin | Point |
| LIFT_B_W | lift_bank | Thang máy B Tây | Polygon |
| LIFT_B_E | lift_bank | Thang máy B Đông | Polygon |
| CIRCULATION | circulation | Lối đi và sảnh chung | Polygon |
| EXTERIOR_WALL | wall | Biên trong nhà | LineString |
| ROUTE_STAIR_W | approach_route | Lối vào thoát hiểm Tây | LineString |
| EGRESS_W | shared_landing | Hành lang WC–thang Tây | Polygon |
| ROUTE_STAIR_NE | route | Lối WC Đông–thoát hiểm Đông Bắc | LineString |

Checkpoint candidates (all inactive, UNVERIFIED): `STAIR_N` (BLOCKED_NO_PUBLIC_LANDING), `STAIR_W` (BLOCKED_NO_PUBLIC_LANDING), `STAIR_NE` (SOURCE_BOUNDARY_CANDIDATE), `LIFT_A` (SOURCE_BOUNDARY_CANDIDATE), `STAIR_SW` (SOURCE_BOUNDARY_CANDIDATE), `STAIR_SE` (SOURCE_BOUNDARY_CANDIDATE), `ESC_B` (SOURCE_BOUNDARY_CANDIDATE), `ESC_A_W` (SOURCE_BOUNDARY_CANDIDATE), `ESC_A_E` (SOURCE_BOUNDARY_CANDIDATE), `DOOR_SW` (SOURCE_BOUNDARY_CANDIDATE), `DOOR_SE` (SOURCE_BOUNDARY_CANDIDATE), `DOOR_E` (SOURCE_BOUNDARY_CANDIDATE), `DOOR_N_SERVICE` (BLOCKED_NO_PUBLIC_LANDING), `LIFT_B_W` (SOURCE_BOUNDARY_CANDIDATE), `LIFT_B_E` (SOURCE_BOUNDARY_CANDIDATE).

## F2 — layer F2, floorOrder 1

73 features. Source role counts: `{"goods_lift_zone": 1, "service": 3, "escape_stair": 5, "lift_bank": 3, "entrance": 4, "wc": 2, "tenant": 45, "well": 3, "escalator": 3, "circulation": 1, "wall": 1, "route": 2}`.

| Feature ID | Source role | Name | Geometry |
|---|---|---|---|
| GOODS_N | goods_lift_zone | Thang hàng Bắc | Polygon |
| SERVICE_N | service | Phụ trợ giữa thang hàng và thoát hiểm Bắc | Polygon |
| STAIR_N | escape_stair | Thoát hiểm Bắc | Polygon |
| LIFT_B_W | lift_bank | Thang máy B Tây | Polygon |
| LIFT_B_E | lift_bank | Thang máy B Đông | Polygon |
| ENTRANCE_PARKING | entrance | Cửa nối bãi xe | LineString |
| STAIR_W | escape_stair | Thoát hiểm Tây | Polygon |
| WC_W | wc | WC Tây | Polygon |
| STAIR_NE | escape_stair | Thoát hiểm Đông Bắc | Polygon |
| SERVICE_E | service | Phụ trợ Đông — giữ chung | Polygon |
| WC_E | wc | WC Đông | Polygon |
| LIFT_A | lift_bank | Thang máy A | Polygon |
| DECATHLON | tenant | DECATHLON | Polygon |
| TACINS | tenant | TAC.INS | Polygon |
| MCA | tenant | M.C.A | Polygon |
| JOVEN | tenant | JOVEN | Polygon |
| OLV | tenant | OLV | Polygon |
| SHOP_217 | tenant | 2-17 — chưa rõ tên | Polygon |
| SHOP_218 | tenant | 2-18 — chưa rõ tên | Polygon |
| SLINE | tenant | SLINE | Polygon |
| MIALALA | tenant | MIALALA | Polygon |
| WANABEE | tenant | WANABEE | Polygon |
| JOCKEY | tenant | JOCKEY | Polygon |
| VERA | tenant | VERA | Polygon |
| CORFLEX | tenant | CORFLEX | Polygon |
| TRIUMPH | tenant | TRIUMPH | Polygon |
| BONBON | tenant | BON BON | Polygon |
| HMT | tenant | HMT MODA | Polygon |
| CALIE | tenant | CALIE | Polygon |
| SNEAKER | tenant | SNEAKER BUZZ | Polygon |
| HAPAS | tenant | HAPAS | Polygon |
| JUNO | tenant | JUNO | Polygon |
| TOMOYO | tenant | TOMOYO | Polygon |
| LEMINO | tenant | LEMINO | Polygon |
| MARC | tenant | MARC | Polygon |
| BITAS | tenant | BITA’S | Polygon |
| PIERRE | tenant | PIERRE CARDIN | Polygon |
| WATSONS | tenant | WATSONS | Polygon |
| PUCINI | tenant | PUCINI | Polygon |
| GIORDANO | tenant | GIORDANO | Polygon |
| COLOR | tenant | COLOR BOX | Polygon |
| MYAN | tenant | MYAN | Polygon |
| MATSUMOTO | tenant | MATSUMOTO KIYOSHI | Polygon |
| FRONT_0 | tenant | FILA | Polygon |
| FRONT_1 | tenant | CROCS | Polygon |
| FRONT_2 | tenant | SAMSONITE | Polygon |
| FRONT_3 | tenant | MLB | Polygon |
| FRONT_4 | tenant | NEW BALANCE | Polygon |
| FRONT_5 | tenant | LEE | Polygon |
| FRONT_6 | tenant | XTEP | Polygon |
| FRONT_7 | tenant | HAVAIANAS | Polygon |
| FRONT_8 | tenant | SKECHERS | Polygon |
| LINING | tenant | LINING | Polygon |
| MAXX | tenant | MAXXSPORT | Polygon |
| STAIR_SW | escape_stair | Thoát hiểm trước Tây | Polygon |
| STAIR_SE | escape_stair | Thoát hiểm trước Đông | Polygon |
| CHAU | tenant | CHAUTFIFTH | Polygon |
| SONY | tenant | SONY | Polygon |
| SWENSEN | tenant | SWENSEN’S | Polygon |
| WELL_A_W | well | Giếng thang cuốn A W | Polygon |
| ESC_A_W | escalator | Thang cuốn A W | Polygon |
| WELL_A_E | well | Giếng thang cuốn A E | Polygon |
| ESC_A_E | escalator | Thang cuốn A E | Polygon |
| ATRIUM_MID | well | Khoảng thông tầng giữa | Polygon |
| ESC_B | escalator | Thang cuốn B | Polygon |
| CORE_SERVICE_REMAINDER | service | Không gian phụ trợ quanh lõi thang | MultiPolygon |
| CIRCULATION | circulation | Lối đi và sảnh chung | Polygon |
| EXTERIOR_WALL | wall | Biên trong nhà | LineString |
| ACCESS_FRONT_SW | entrance | Lối tiếp cận thang trước Tây | LineString |
| ACCESS_FRONT_SE | entrance | Lối tiếp cận thang trước Đông | LineString |
| ACCESS_NE | entrance | Lối vào thang thoát hiểm Đông Bắc | LineString |
| ROUTE_STAIR_W | route | Lối vào thoát hiểm Tây | LineString |
| ROUTE_STAIR_NE | route | Lối WC Đông–thoát hiểm Đông Bắc | LineString |

Checkpoint candidates (all inactive, UNVERIFIED): `STAIR_N` (BLOCKED_NO_PUBLIC_LANDING), `LIFT_B_W` (SOURCE_BOUNDARY_CANDIDATE), `LIFT_B_E` (SOURCE_BOUNDARY_CANDIDATE), `ENTRANCE_PARKING` (BLOCKED_NO_PUBLIC_LANDING), `STAIR_W` (SOURCE_BOUNDARY_CANDIDATE), `STAIR_NE` (SOURCE_BOUNDARY_CANDIDATE), `LIFT_A` (SOURCE_BOUNDARY_CANDIDATE), `STAIR_SW` (SOURCE_BOUNDARY_CANDIDATE), `STAIR_SE` (SOURCE_BOUNDARY_CANDIDATE), `ESC_A_W` (SOURCE_BOUNDARY_CANDIDATE), `ESC_A_E` (SOURCE_BOUNDARY_CANDIDATE), `ESC_B` (SOURCE_BOUNDARY_CANDIDATE), `ACCESS_FRONT_SW` (SOURCE_BOUNDARY_CANDIDATE), `ACCESS_FRONT_SE` (SOURCE_BOUNDARY_CANDIDATE), `ACCESS_NE` (SOURCE_BOUNDARY_CANDIDATE).

## F3 — layer F3, floorOrder 2

54 features. Source role counts: `{"goods_lift_zone": 1, "escape_stair": 5, "lift_bank": 3, "entrance": 1, "wc": 2, "service": 2, "tenant": 27, "well": 3, "escalator": 3, "circulation": 1, "wall": 1, "connection": 2, "route": 3}`.

| Feature ID | Source role | Name | Geometry |
|---|---|---|---|
| GOODS_N | goods_lift_zone | Thang hàng Bắc | Polygon |
| STAIR_N | escape_stair | Thoát hiểm Bắc | Polygon |
| LIFT_B_W | lift_bank | Thang máy B Tây | Polygon |
| LIFT_B_E | lift_bank | Thang máy B Đông | Polygon |
| ENTRANCE_PARKING | entrance | Cửa nối bãi xe | LineString |
| STAIR_W | escape_stair | Thoát hiểm Tây | Polygon |
| WC_W | wc | WC Tây / em bé / hỗ trợ | Polygon |
| STAIR_NE | escape_stair | Thoát hiểm Đông Bắc | Polygon |
| SERVICE_E | service | Phụ trợ Đông — giữ chung | Polygon |
| WC_E | wc | WC Đông / em bé / hỗ trợ | Polygon |
| LIFT_A | lift_bank | Thang máy A | Polygon |
| TRUNG_NGUYEN | tenant | TRUNG NGUYÊN COFFEE | Polygon |
| MOCHI | tenant | MOCHI SWEETS | Polygon |
| BOOK_CITY | tenant | PHƯƠNG NAM BOOK CITY | Polygon |
| BALABALA | tenant | BALABALA | Polygon |
| NINOMAXX | tenant | NINOMAXX | Polygon |
| BUGFUN | tenant | BUGFUN DIY | Polygon |
| BALABALA_KIDS | tenant | BALABALA KIDS | Polygon |
| KUWIE | tenant | KUWIE | Polygon |
| MOMOTAROU | tenant | MOMOTAROU | Polygon |
| POP_MART | tenant | POP MART | Polygon |
| LUG | tenant | LUG.VN | Polygon |
| ILA | tenant | ILA | Polygon |
| FRONT_0 | tenant | VITIMEX | Polygon |
| FRONT_1 | tenant | BELLUNI | Polygon |
| FRONT_2 | tenant | JOHN HENRY / FREELANCER | Polygon |
| FRONT_3 | tenant | US POLO ASSN | Polygon |
| FRONT_4 | tenant | PHOTO OBJET | Polygon |
| FRONT_5 | tenant | LEVENTS | Polygon |
| FRONT_6 | tenant | JOY DIARY | Polygon |
| FRONT_7 | tenant | IEF | Polygon |
| FRONT_8 | tenant | MINISO | Polygon |
| RABITY | tenant | RABITY | Polygon |
| MINISO_E | tenant | MINISO Đông | Polygon |
| MAYCHA | tenant | MAYCHA | Polygon |
| SENSE_TEA | tenant | SENSE TEA | Polygon |
| V64 | tenant | V-SIXTY FOUR | Polygon |
| INSIDEMEN | tenant | INSIDEMEN | Polygon |
| STAIR_SW | escape_stair | Thoát hiểm trước Tây | Polygon |
| STAIR_SE | escape_stair | Thoát hiểm trước Đông | Polygon |
| WELL_A_W | well | Giếng thang cuốn A 1 | Polygon |
| ESC_A_W | escalator | Thang cuốn A 1 | Polygon |
| WELL_A_E | well | Giếng thang cuốn A 2 | Polygon |
| ESC_A_E | escalator | Thang cuốn A 2 | Polygon |
| ATRIUM_MID | well | Khoảng thông tầng giữa | Polygon |
| ESC_B | escalator | Thang cuốn B | Polygon |
| CIRCULATION | circulation | Lối đi và sảnh chung | Polygon |
| EXTERIOR_WALL | wall | Biên trong nhà | LineString |
| SERVICE_N | service | Phụ trợ Bắc — giữ chung | Polygon |
| LANDING_ESC_A_W | connection | Chiếu nghỉ Thang cuốn A 1 | LineString |
| LANDING_ESC_A_E | connection | Chiếu nghỉ Thang cuốn A 2 | LineString |
| ROUTE_GOODS_N_WEST | route | Thang hàng Bắc ra sảnh qua dải bên hông | LineString |
| ROUTE_STAIR_W | route | Lối vào thoát hiểm Tây | LineString |
| ROUTE_STAIR_NE | route | Lối WC Đông–thoát hiểm Đông Bắc | LineString |

Checkpoint candidates (all inactive, UNVERIFIED): `STAIR_N` (BLOCKED_NO_PUBLIC_LANDING), `LIFT_B_W` (SOURCE_BOUNDARY_CANDIDATE), `LIFT_B_E` (SOURCE_BOUNDARY_CANDIDATE), `ENTRANCE_PARKING` (SOURCE_BOUNDARY_CANDIDATE), `STAIR_W` (SOURCE_BOUNDARY_CANDIDATE), `STAIR_NE` (SOURCE_BOUNDARY_CANDIDATE), `LIFT_A` (SOURCE_BOUNDARY_CANDIDATE), `STAIR_SW` (SOURCE_BOUNDARY_CANDIDATE), `STAIR_SE` (SOURCE_BOUNDARY_CANDIDATE), `ESC_A_W` (SOURCE_BOUNDARY_CANDIDATE), `ESC_A_E` (SOURCE_BOUNDARY_CANDIDATE), `ESC_B` (SOURCE_BOUNDARY_CANDIDATE).

## F4 — layer F4, floorOrder 3

47 features. Source role counts: `{"goods_lift_zone": 1, "escape_stair": 5, "lift_bank": 3, "entrance": 1, "wc": 2, "service": 2, "tenant": 19, "well": 3, "escalator": 3, "circulation": 1, "wall": 1, "connection": 2, "route": 2, "approach_route": 1, "shared_landing": 1}`.

| Feature ID | Source role | Name | Geometry |
|---|---|---|---|
| GOODS_N | goods_lift_zone | Thang hàng Bắc | Polygon |
| STAIR_N | escape_stair | Thoát hiểm Bắc | Polygon |
| LIFT_B_W | lift_bank | Thang máy B Tây | Polygon |
| LIFT_B_E | lift_bank | Thang máy B Đông | Polygon |
| ENTRANCE_PARKING | entrance | Cửa nối bãi xe | LineString |
| STAIR_W | escape_stair | Thoát hiểm Tây | Polygon |
| WC_W | wc | WC Tây / em bé / hỗ trợ | Polygon |
| STAIR_NE | escape_stair | Thoát hiểm Đông Bắc | Polygon |
| SERVICE_E | service | Phụ trợ Đông — giữ chung | Polygon |
| WC_E | wc | WC Đông / em bé / hỗ trợ | Polygon |
| LIFT_A | lift_bank | Thang máy A | Polygon |
| HAIDILAO | tenant | HAIDILAO | Polygon |
| KKV | tenant | KKV | Polygon |
| ACE | tenant | ACE HOME CENTER | Polygon |
| BIGFUN_PLAY | tenant | BIG FUN PLAYGROUND | Polygon |
| PHOTO_W | tenant | PHOTO TIME Tây | Polygon |
| BIGFUN_TEEN | tenant | BIG FUN TEEN CLUB | Polygon |
| FRONT_0 | tenant | LOCK & LOCK | Polygon |
| FRONT_1 | tenant | CINESPHERE | Polygon |
| FRONT_2 | tenant | AKEMI | Polygon |
| FRONT_3 | tenant | FOREVER | Polygon |
| FRONT_4 | tenant | LIZD | Polygon |
| FRONT_5 | tenant | PHOTO TIME | Polygon |
| FRONT_6 | tenant | MY KINGDOM | Polygon |
| FRONT_7 | tenant | GUSTAVO GANO | Polygon |
| FRONT_8 | tenant | HIKOSEN CARA | Polygon |
| ANDES | tenant | ANDES | Polygon |
| ELMICH | tenant | ELMICH | Polygon |
| MINIGOOD | tenant | MINIGOOD | Polygon |
| INNO | tenant | INNO | Polygon |
| STAIR_SW | escape_stair | Thoát hiểm trước Tây | Polygon |
| STAIR_SE | escape_stair | Thoát hiểm trước Đông | Polygon |
| WELL_A_W | well | Giếng thang cuốn A 1 | Polygon |
| ESC_A_W | escalator | Thang cuốn A 1 | Polygon |
| WELL_A_E | well | Giếng thang cuốn A 2 | Polygon |
| ESC_A_E | escalator | Thang cuốn A 2 | Polygon |
| ATRIUM_MID | well | Khoảng thông tầng giữa | Polygon |
| ESC_B | escalator | Thang cuốn B | Polygon |
| CIRCULATION | circulation | Lối đi và sảnh chung | Polygon |
| EXTERIOR_WALL | wall | Biên trong nhà | LineString |
| SERVICE_N | service | Phụ trợ Bắc — giữ chung | Polygon |
| LANDING_ESC_A_W | connection | Chiếu nghỉ Thang cuốn A 1 | LineString |
| LANDING_ESC_A_E | connection | Chiếu nghỉ Thang cuốn A 2 | LineString |
| ROUTE_GOODS_N_WEST | route | Thang hàng Bắc ra sảnh qua dải bên hông | LineString |
| ROUTE_STAIR_W | approach_route | Lối vào thoát hiểm Tây | LineString |
| EGRESS_W | shared_landing | Hành lang WC–thang Tây | Polygon |
| ROUTE_STAIR_NE | route | Lối WC Đông–thoát hiểm Đông Bắc | LineString |

Checkpoint candidates (all inactive, UNVERIFIED): `STAIR_N` (BLOCKED_NO_PUBLIC_LANDING), `LIFT_B_W` (SOURCE_BOUNDARY_CANDIDATE), `LIFT_B_E` (SOURCE_BOUNDARY_CANDIDATE), `ENTRANCE_PARKING` (SOURCE_BOUNDARY_CANDIDATE), `STAIR_W` (BLOCKED_NO_PUBLIC_LANDING), `STAIR_NE` (SOURCE_BOUNDARY_CANDIDATE), `LIFT_A` (SOURCE_BOUNDARY_CANDIDATE), `STAIR_SW` (SOURCE_BOUNDARY_CANDIDATE), `STAIR_SE` (SOURCE_BOUNDARY_CANDIDATE), `ESC_A_W` (SOURCE_BOUNDARY_CANDIDATE), `ESC_A_E` (SOURCE_BOUNDARY_CANDIDATE), `ESC_B` (BLOCKED_NO_PUBLIC_LANDING).

## F5 — layer F5, floorOrder 4

47 features. Source role counts: `{"goods_lift_zone": 1, "escape_stair": 5, "lift_bank": 3, "entrance": 1, "wc": 2, "service": 2, "tenant": 20, "well": 3, "escalator": 3, "circulation": 1, "wall": 1, "connection": 2, "route": 3}`.

| Feature ID | Source role | Name | Geometry |
|---|---|---|---|
| GOODS_N | goods_lift_zone | Thang hàng Bắc | Polygon |
| STAIR_N | escape_stair | Thoát hiểm Bắc | Polygon |
| LIFT_B_W | lift_bank | Thang máy B Tây | Polygon |
| LIFT_B_E | lift_bank | Thang máy B Đông | Polygon |
| ENTRANCE_PARKING | entrance | Cửa nối bãi xe | LineString |
| STAIR_W | escape_stair | Thoát hiểm Tây | Polygon |
| WC_W | wc | WC Tây / em bé / hỗ trợ | Polygon |
| STAIR_NE | escape_stair | Thoát hiểm Đông Bắc | Polygon |
| SERVICE_E | service | Phụ trợ Đông — giữ chung | Polygon |
| WC_E | wc | WC Đông / em bé / hỗ trợ | Polygon |
| LIFT_A | lift_bank | Thang máy A | Polygon |
| SUSHIX | tenant | SUSHI X | Polygon |
| CLOUD | tenant | CLOUD POT | Polygon |
| DAO | tenant | DAO NIU GUO | Polygon |
| POWERBOWL | tenant | POWERBOWL 388 | Polygon |
| WOW | tenant | WOW YAKINIKU | Polygon |
| KICHI | tenant | KICHI KICHI | Polygon |
| GOGI | tenant | GOGI HOUSE | Polygon |
| XING | tenant | XING FU TANG | Polygon |
| TEXAS | tenant | TEXAS CHICKEN | Polygon |
| CHAO | tenant | CHÁO CÁ TRỐNG CƠM | Polygon |
| HOANGYEN | tenant | BUFFET HOÀNG YẾN | Polygon |
| FRONT_0 | tenant | THAI EXPRESS | Polygon |
| FRONT_1 | tenant | TIANXIN | Polygon |
| FRONT_2 | tenant | TAIPAN | Polygon |
| FRONT_3 | tenant | KHAO LAO | Polygon |
| FRONT_4 | tenant | CHANG | Polygon |
| FRONT_5 | tenant | BONCHON | Polygon |
| SUSHIKEI | tenant | SUSHI KEI | Polygon |
| CRYSTAL | tenant | CRYSTAL JADE | Polygon |
| KOHAKU | tenant | KOHAKU SUSHI | Polygon |
| STAIR_SW | escape_stair | Thoát hiểm trước Tây | Polygon |
| STAIR_SE | escape_stair | Thoát hiểm trước Đông | Polygon |
| WELL_A_W | well | Giếng thang cuốn A 1 | Polygon |
| ESC_A_W | escalator | Thang cuốn A 1 | Polygon |
| WELL_A_E | well | Giếng thang cuốn A 2 | Polygon |
| ESC_A_E | escalator | Thang cuốn A 2 | Polygon |
| ATRIUM_MID | well | Khoảng thông tầng giữa | Polygon |
| ESC_B | escalator | Thang cuốn B | Polygon |
| CIRCULATION | circulation | Lối đi và sảnh chung | Polygon |
| EXTERIOR_WALL | wall | Biên trong nhà | LineString |
| SERVICE_N | service | Phụ trợ Bắc — giữ chung | Polygon |
| LANDING_ESC_A_W | connection | Chiếu nghỉ Thang cuốn A 1 | LineString |
| LANDING_ESC_A_E | connection | Chiếu nghỉ Thang cuốn A 2 | LineString |
| ROUTE_GOODS_N_WEST | route | Thang hàng Bắc ra sảnh qua dải bên hông | LineString |
| ROUTE_STAIR_W | route | Lối vào thoát hiểm Tây | LineString |
| ROUTE_STAIR_NE | route | Lối WC Đông–thoát hiểm Đông Bắc | LineString |

Checkpoint candidates (all inactive, UNVERIFIED): `STAIR_N` (BLOCKED_NO_PUBLIC_LANDING), `LIFT_B_W` (SOURCE_BOUNDARY_CANDIDATE), `LIFT_B_E` (SOURCE_BOUNDARY_CANDIDATE), `ENTRANCE_PARKING` (SOURCE_BOUNDARY_CANDIDATE), `STAIR_W` (SOURCE_BOUNDARY_CANDIDATE), `STAIR_NE` (SOURCE_BOUNDARY_CANDIDATE), `LIFT_A` (SOURCE_BOUNDARY_CANDIDATE), `STAIR_SW` (SOURCE_BOUNDARY_CANDIDATE), `STAIR_SE` (SOURCE_BOUNDARY_CANDIDATE), `ESC_A_W` (SOURCE_BOUNDARY_CANDIDATE), `ESC_A_E` (SOURCE_BOUNDARY_CANDIDATE), `ESC_B` (SOURCE_BOUNDARY_CANDIDATE).

## F6 — layer F6, floorOrder 5

49 features. Source role counts: `{"goods_lift_zone": 1, "lift_bank": 3, "tenant": 22, "wc": 2, "escape_stair": 6, "well": 3, "escalator": 2, "circulation": 1, "wall": 1, "route": 6, "connection": 2}`.

| Feature ID | Source role | Name | Geometry |
|---|---|---|---|
| GOODS_N | goods_lift_zone | Cụm thang hàng phía Bắc | Polygon |
| LIFT_A | lift_bank | Cụm thang máy A | Polygon |
| F6_602 | tenant | MIKADO SUSHI | Polygon |
| F6_603 | tenant | H BBQ BUFFET | Polygon |
| F6_603A | tenant | DOOKKI | Polygon |
| F6_606 | tenant | THE PIZZA COMPANY | Polygon |
| DAIRY_QUEEN | tenant | DAIRY QUEEN | Polygon |
| F6_601 | tenant | CGV CINEMAS | MultiPolygon |
| WC_CGV | wc | WC / hỗ trợ trong CGV | Point |
| STAIR_N | escape_stair | Thang thoát hiểm Bắc | Polygon |
| STAIR_NE | escape_stair | Thang thoát hiểm Đông Bắc | Polygon |
| STAIR_W | escape_stair | Thang thoát hiểm Tây | Polygon |
| WC_W | wc | WC Tây / hỗ trợ | Polygon |
| F6_619 | tenant | SHABU YA | Polygon |
| F6_617 | tenant | LOK LOK HOTPOT | Polygon |
| F6_616B | tenant | KING BBQ | Polygon |
| F6_616A | tenant | MEI WEI | Polygon |
| STAIR_SW | escape_stair | Thang thoát hiểm trước Tây | Polygon |
| F6_615 | tenant | CHANG KANG KUNG | Polygon |
| F6_613A | tenant | JOOPI | Polygon |
| F6_613 | tenant | HOT POT STORY | Polygon |
| F6_612 | tenant | TASAKI BBQ | Polygon |
| F6_611 | tenant | AL FRESCO’S | Polygon |
| F6_610 | tenant | LẨU NƯỚNG 88 | Polygon |
| F6_608 | tenant | MARUKAME UDON | Polygon |
| F6_609 | tenant | CHILLI THÁI | Polygon |
| STAIR_SE | escape_stair | Thang thoát hiểm trước Đông | Polygon |
| F6_618 | tenant | CHIKMAX | Polygon |
| F6_618A1 | tenant | BOBAPOP | Polygon |
| F6_607AB | tenant | MARUKAME UDON | Polygon |
| F6_607C | tenant | LUK PUFF | Polygon |
| WELL_A_W | well | Giếng thang A Tây | Polygon |
| WELL_A_E | well | Giếng thang A Đông | Polygon |
| ATRIUM_C | well | Thông tầng giữa | Polygon |
| ESC_A_W | escalator | Thang cuốn A Tây | Polygon |
| ESC_A_E | escalator | Thang cuốn A Đông | Polygon |
| LIFT_B_W | lift_bank | Thang máy B Tây | Polygon |
| LIFT_B_E | lift_bank | Thang máy B Đông | Polygon |
| CIRCULATION | circulation | Lối đi và sảnh chung | Polygon |
| EXTERIOR_WALL | wall | Biên trong nhà | LineString |
| STAIR_CGV_EXTRA_N | escape_stair | Thoát hiểm CGV phía Bắc — ký hiệu bổ sung | Point |
| ROUTE_CGV_STAIR_N | route | Lối nội bộ CGV ra sảnh Zone A | LineString |
| ROUTE_CGV_LIFT_B_W | route | Lối nội bộ CGV ra sảnh Zone A | LineString |
| ROUTE_CGV_LIFT_B_E | route | Lối nội bộ CGV ra sảnh Zone A | LineString |
| ROUTE_CGV_STAIR_NE | route | Lối nội bộ CGV ra sảnh Zone A | LineString |
| LANDING_ESC_A_W | connection | Chiếu nghỉ Thang cuốn A Tây | LineString |
| LANDING_ESC_A_E | connection | Chiếu nghỉ Thang cuốn A Đông | LineString |
| ROUTE_GOODS_WEST | route | Thang hàng ra sảnh qua hành lang bên hông | LineString |
| ROUTE_STAIR_W | route | Lối duy nhất vào thoát hiểm Tây | LineString |

Checkpoint candidates (all inactive, UNVERIFIED): `LIFT_A` (SOURCE_BOUNDARY_CANDIDATE), `STAIR_N` (SOURCE_BOUNDARY_CANDIDATE), `STAIR_NE` (SOURCE_BOUNDARY_CANDIDATE), `STAIR_W` (SOURCE_BOUNDARY_CANDIDATE), `STAIR_SW` (SOURCE_BOUNDARY_CANDIDATE), `STAIR_SE` (SOURCE_BOUNDARY_CANDIDATE), `ESC_A_W` (SOURCE_BOUNDARY_CANDIDATE), `ESC_A_E` (SOURCE_BOUNDARY_CANDIDATE), `LIFT_B_W` (SOURCE_BOUNDARY_CANDIDATE), `LIFT_B_E` (SOURCE_BOUNDARY_CANDIDATE), `STAIR_CGV_EXTRA_N` (BLOCKED_NO_PUBLIC_LANDING).

## F7 — layer F7, floorOrder 6

18 features. Source role counts: `{"service": 1, "tenant": 2, "lift_bank": 3, "escape_stair": 3, "well": 3, "escalator": 2, "circulation": 1, "wall": 1, "connection": 2}`.

| Feature ID | Source role | Name | Geometry |
|---|---|---|---|
| TECHNICAL | service | Tầng kỹ thuật — khu vực giữ chung | Polygon |
| F7_701 | tenant | CÔNG TY ĐẦU TƯ VÀ XÂY DỰNG BẮC BÌNH | Polygon |
| LIFT_A | lift_bank | Cụm thang máy A | Polygon |
| LIFT_B_W | lift_bank | Thang máy B Tây | Polygon |
| LIFT_B_E | lift_bank | Thang máy B Đông | Polygon |
| STAIR_W | escape_stair | Thang thoát hiểm Tây | Polygon |
| STAIR_SW | escape_stair | Thang thoát hiểm trước Tây | Polygon |
| STAIR_SE | escape_stair | Thang thoát hiểm trước Đông | Polygon |
| WELL_A_W | well | Giếng thang A Tây | Polygon |
| WELL_A_E | well | Giếng thang A Đông | Polygon |
| ATRIUM_C | well | Thông tầng giữa | Polygon |
| ESC_A_W | escalator | Thang cuốn A Tây | Polygon |
| ESC_A_E | escalator | Thang cuốn A Đông | Polygon |
| CITYGYM | tenant | CITYGYM / RAINBOW | MultiPolygon |
| CIRCULATION | circulation | Lối đi và sảnh chung | Polygon |
| EXTERIOR_WALL | wall | Biên trong nhà | LineString |
| LANDING_ESC_A_W | connection | Chiếu nghỉ Thang cuốn A Tây | LineString |
| LANDING_ESC_A_E | connection | Chiếu nghỉ Thang cuốn A Đông | LineString |

Checkpoint candidates (all inactive, UNVERIFIED): `LIFT_A` (SOURCE_BOUNDARY_CANDIDATE), `LIFT_B_W` (SOURCE_BOUNDARY_CANDIDATE), `LIFT_B_E` (SOURCE_BOUNDARY_CANDIDATE), `STAIR_W` (BLOCKED_NO_PUBLIC_LANDING), `STAIR_SW` (SOURCE_BOUNDARY_CANDIDATE), `STAIR_SE` (SOURCE_BOUNDARY_CANDIDATE), `ESC_A_W` (SOURCE_BOUNDARY_CANDIDATE), `ESC_A_E` (SOURCE_BOUNDARY_CANDIDATE).
