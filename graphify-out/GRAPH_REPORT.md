# Graph Report - Indoor_Wayfinding_V1  (2026-11-18)

## Corpus Check
- 123 files · ~369,315 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 45 file(s) not represented in the graph (top: .geojson 31, .xml 9, .example 1)
- WARNING: 45 of 168 files seen (27%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 3456 nodes · 6458 edges · 194 communities (75 shown, 119 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 371 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Code community 0
- Code community 1
- Code community 2
- Code community 3
- Code community 4
- Code community 5
- Code community 6
- Code community 7
- Code community 8
- Code community 9
- Code community 10
- Code community 11
- Code community 12
- Code community 13
- Code community 14
- Code community 15
- Code community 16
- Code community 17
- Code community 18
- Code community 19
- Code community 20
- Code community 21
- Code community 22
- Code community 23
- Code community 24
- Code community 25
- Code community 26
- Code community 27
- Code community 28
- Code community 29
- Code community 30
- Code community 31
- Code community 32
- Code community 33
- Code community 34
- Code community 35
- Code community 36
- Code community 37
- Code community 38
- Code community 39
- Code community 40
- Code community 41
- Code community 42
- Code community 43
- Code community 44
- Code community 45
- Code community 46
- Code community 47
- Code community 48
- Code community 49
- Code community 50
- Code community 51
- Code community 52
- Code community 53
- Code community 54
- Code community 55
- Code community 56
- Code community 57
- Code community 58
- Code community 59
- Code community 60
- Code community 61
- Code community 62
- Code community 63
- Code community 64
- Code community 65
- Code community 66
- Code community 67
- Code community 68
- Code community 69
- Code community 70
- Code community 71
- Code community 72
- Code community 73
- Code community 74
- Code community 75
- Code community 76
- Code community 77
- Code community 78
- Code community 79
- Code community 80
- Code community 81
- Code community 82
- Code community 83
- Code community 84
- Code community 85
- Code community 86
- Code community 87
- Code community 88
- Code community 90
- Code community 91
- Code community 92
- Code community 93
- Code community 94
- Code community 95
- Code community 96
- Code community 97
- Code community 98
- Code community 99
- Code community 100
- Code community 101
- Code community 102
- Code community 103
- Code community 104
- Code community 105
- Code community 106
- Code community 107
- Code community 108
- Code community 109
- Code community 110
- Code community 111
- Code community 112
- Code community 113
- Code community 114
- Code community 115
- Code community 116
- Code community 117
- Code community 118
- Code community 119
- Code community 120
- Code community 121
- Code community 122
- Code community 123
- Code community 124
- Code community 125
- Code community 126
- Code community 127
- Code community 128
- Code community 129
- Code community 130
- Code community 131
- Code community 132
- Code community 133
- Code community 134
- Code community 135
- Code community 136
- Code community 137
- Code community 138
- Code community 139
- Code community 140
- Code community 141
- Code community 142
- Code community 144
- Code community 145
- Code community 146
- Code community 147
- Code community 148
- Code community 149
- Code community 150
- Code community 151
- Code community 152
- Code community 153
- Code community 154
- Code community 155
- Code community 156
- Code community 159
- Code community 160
- Code community 161
- Code community 162
- Code community 163
- Code community 164
- Code community 165
- Code community 166
- Code community 167
- Code community 168
- Code community 169
- Code community 170
- Code community 171
- Code community 172
- Code community 174
- Code community 177
- Code community 178
- Code community 180
- Code community 181
- Code community 182
- Code community 183

## God Nodes (most connected - your core abstractions)
1. `Vector3` - 114 edges
2. `Vector2` - 89 edges
3. `warn()` - 70 edges
4. `Object3D` - 70 edges
5. `BufferGeometry` - 70 edges
6. `Vector4` - 66 edges
7. `BufferAttribute` - 53 edges
8. `$` - 50 edges
9. `Matrix4` - 50 edges
10. `WebGLRenderer` - 50 edges

## Surprising Connections (you probably didn't know these)
- `AcceptanceLifecycle` --uses--> `User`  [INFERRED]
  qa/test_acceptance_lifecycle.py → accounts/models.py
- `DynamicAcceptance` --uses--> `User`  [INFERRED]
  qa/test_dynamic_acceptance.py → accounts/models.py
- `Command` --uses--> `User`  [INFERRED]
  wayfinding/management/commands/seed_demo.py → accounts/models.py
- `BackendTests` --uses--> `User`  [INFERRED]
  wayfinding/tests.py → accounts/models.py
- `SecurityAcceptance` --uses--> `ResetGrant`  [INFERRED]
  qa/test_security_acceptance.py → accounts/models.py

## Import Cycles
- None detected.

## Communities (194 total, 119 thin omitted)

### Community 0 - "Code community 0"
Cohesion: 0.01
Nodes (224): _addedEvent, _alignedPosition, _axis, _basePosition, _batchIntersects, _boneMatrix, _box, _box3 (+216 more)

### Community 1 - "Code community 1"
Cohesion: 0.01
Nodes (39): _cache, ColorManagement, DefaultLoadingManager, getConsoleFunction(), InterpolationSamplingMode, InterpolationSamplingType, MathUtils, MOUSE (+31 more)

### Community 2 - "Code community 2"
Cohesion: 0.08
Nodes (61): base(), checkpoints, clearCheckpoint(), cpMap, editCheckpoint(), features, getFeatures(), loadBuilding() (+53 more)

### Community 3 - "Code community 3"
Cohesion: 0.12
Nodes (48): error(), guard(), decorator(), wrapped(), response(), Command, AuditLog, Building (+40 more)

### Community 4 - "Code community 4"
Cohesion: 0.07
Nodes (20): Command, Command, AdminAccountAudit, ResetGrant, RestrictedUserManager, User, Meta, admins() (+12 more)

### Community 7 - "Code community 7"
Cohesion: 0.07
Nodes (34): error(), WebGLInfo(), update(), WebGLState(), ColorBuffer(), compressedTexImage2D(), compressedTexImage3D(), compressedTexSubImage2D() (+26 more)

### Community 8 - "Code community 8"
Cohesion: 0.08
Nodes (13): RenderingAcceptance, prepare(), prepare_synthetic(), write_reports(), audit(), _identifier(), import_floor(), _json_limits() (+5 more)

### Community 9 - "Code community 9"
Cohesion: 0.05
Nodes (3): warnOnce(), WebGLRenderer, checkMaterialsReady()

### Community 10 - "Code community 10"
Cohesion: 0.07
Nodes (12): buildPlane(), convertBufferAttribute(), CapsuleGeometry, CircleGeometry, generateCap(), generateTorso(), Float32BufferAttribute, LatheGeometry (+4 more)

### Community 13 - "Code community 13"
Cohesion: 0.13
Nodes (19): feature(), GISSourceTests, GISUnitTests, synthetic(), access_point_info(), _attach(), build_graph(), connector_links() (+11 more)

### Community 16 - "Code community 16"
Cohesion: 0.09
Nodes (4): ascIdSort(), BatchedMesh, copyArrayContents(), MultiDrawRenderList

### Community 17 - "Code community 17"
Cohesion: 0.06
Nodes (12): AmbientLight, Fog, FogExp2, HemisphereLight, Light, LightProbe, LineLoop, getGeometry() (+4 more)

### Community 19 - "Code community 19"
Cohesion: 0.07
Nodes (9): Material, MeshDepthMaterial, MeshDistanceMaterial, MeshMatcapMaterial, MeshNormalMaterial, MeshToonMaterial, PointsMaterial, ShadowMaterial (+1 more)

### Community 22 - "Code community 22"
Cohesion: 0.08
Nodes (9): AxesHelper, Box3Helper, BoxHelper, GridHelper, LineBasicMaterial, LineDashedMaterial, LineSegments, PolarGridHelper (+1 more)

### Community 23 - "Code community 23"
Cohesion: 0.07
Nodes (8): BufferAttribute, Int16BufferAttribute, Int32BufferAttribute, Int8BufferAttribute, Uint16BufferAttribute, Uint32BufferAttribute, Uint8BufferAttribute, Uint8ClampedBufferAttribute

### Community 24 - "Code community 24"
Cohesion: 0.11
Nodes (31): compareXYSlope(), createNode(), cureLocalIntersections(), earcut(), earcutLinked(), eliminateHole(), eliminateHoles(), filterPoints() (+23 more)

### Community 25 - "Code community 25"
Cohesion: 0.09
Nodes (4): Euler, MeshLambertMaterial, MeshPhongMaterial, Scene

### Community 27 - "Code community 27"
Cohesion: 0.10
Nodes (4): Audio, setQuaternionFromProperEuler(), warn(), allocateTextureUnit()

### Community 28 - "Code community 28"
Cohesion: 0.08
Nodes (10): Layers, WebGLPrograms(), acquireProgram(), getChannel(), getParameters(), getProgramCacheKey(), getProgramCacheKeyBooleans(), getProgramCacheKeyParameters() (+2 more)

### Community 30 - "Code community 30"
Cohesion: 0.10
Nodes (9): handleVertex(), CameraHelper, addLine(), addPoint(), copyAttributeData(), EdgesGeometry, getBoneList(), setPoint() (+1 more)

### Community 31 - "Code community 31"
Cohesion: 0.10
Nodes (4): BufferGeometry, HemisphereLightHelper, InstancedBufferGeometry, TorusKnotGeometry

### Community 32 - "Code community 32"
Cohesion: 0.16
Nodes (27): getByteLength(), getTextureTypeByteLength(), WebGLTextures(), deallocateTexture(), deleteTexture(), generateMipmap(), getDimensions(), getInternalDepthFormat() (+19 more)

### Community 33 - "Code community 33"
Cohesion: 0.11
Nodes (8): AnimationLoader, handleError(), CompressedTextureLoader, DataTextureLoader, FileLoader, readData(), HttpError, LoaderUtils

### Community 35 - "Code community 35"
Cohesion: 0.08
Nodes (21): filterEmptyLine(), generateCubeUVSize(), generateDefines(), generateEnvMapBlendingDefine(), generateEnvMapModeDefine(), generateEnvMapTypeDefine(), generatePrecision(), generateShadowMapTypeDefine() (+13 more)

### Community 36 - "Code community 36"
Cohesion: 0.11
Nodes (5): ArrowHelper, checkIntersection(), DirectionalLightHelper, Line, PlaneHelper

### Community 42 - "Code community 42"
Cohesion: 0.11
Nodes (3): CanvasTexture, FramebufferTexture, Texture

### Community 43 - "Code community 43"
Cohesion: 0.16
Nodes (17): createCanvasElement(), getDFGLUT(), deallocateMaterial(), getProgram(), getUniformList(), markUniformsLightsNeedsUpdate(), materialNeedsLights(), onMaterialDispose() (+9 more)

### Community 45 - "Code community 45"
Cohesion: 0.16
Nodes (10): a(), e(), ii(), n(), oi(), s(), t(), u() (+2 more)

### Community 46 - "Code community 46"
Cohesion: 0.10
Nodes (12): addUniform(), fetchAttributeLocations(), getPureArraySetter(), getShaderErrors(), getSingularSetter(), handleSource(), parseUniform(), PureArrayUniform (+4 more)

### Community 48 - "Code community 48"
Cohesion: 0.20
Nodes (20): WebGLBindingStates(), bindVertexArrayObject(), createBindingState(), createVertexArrayObject(), deleteVertexArrayObject(), disableUnusedAttributes(), dispose(), enableAttribute() (+12 more)

### Community 50 - "Code community 50"
Cohesion: 0.21
Nodes (19): allocTexUnits(), arraysEqual(), copyArray(), setValueM2(), setValueM3(), setValueM4(), setValueT1Array(), setValueT2DArrayArray() (+11 more)

### Community 51 - "Code community 51"
Cohesion: 0.14
Nodes (5): BooleanKeyframeTrack, ColorKeyframeTrack, KeyframeTrack, StringKeyframeTrack, VectorKeyframeTrack

### Community 52 - "Code community 52"
Cohesion: 0.14
Nodes (3): AudioContext, AudioListener, Clock

### Community 53 - "Code community 53"
Cohesion: 0.12
Nodes (4): AudioLoader, ImageLoader, Loader, TextureLoader

### Community 57 - "Code community 57"
Cohesion: 0.18
Nodes (11): BoxGeometry, cloneUniforms(), CubeCamera, getUnlitUniformColorSpace(), mergeUniforms(), WebGLBackground(), addToRenderList(), getBackground() (+3 more)

### Community 64 - "Code community 64"
Cohesion: 0.17
Nodes (8): cloneUniformsGroups(), RawShaderMaterial, ShaderMaterial, _getBlurShader(), _getCommonVertexShader(), _getCubemapMaterial(), _getEquirectMaterial(), _getGGXShader()

### Community 65 - "Code community 65"
Cohesion: 0.13
Nodes (5): DodecahedronGeometry, IcosahedronGeometry, OctahedronGeometry, PolyhedronGeometry, TetrahedronGeometry

### Community 69 - "Code community 69"
Cohesion: 0.13
Nodes (8): shadowCastingAndTexturingLightsFirst(), ShadowUniformsCache(), UniformsCache(), WebGLLights(), setup(), WebGLRenderState(), WebGLRenderStates(), get()

### Community 70 - "Code community 70"
Cohesion: 0.20
Nodes (4): Data3DTexture, RenderTarget, RenderTarget3D, WebGL3DRenderTarget

### Community 75 - "Code community 75"
Cohesion: 0.33
Nodes (14): WebGLMaterials(), refreshMaterialUniforms(), refreshTransformUniform(), refreshUniformsCommon(), refreshUniformsDash(), refreshUniformsDistance(), refreshUniformsLine(), refreshUniformsMatcap() (+6 more)

### Community 77 - "Code community 77"
Cohesion: 0.22
Nodes (4): ImportAcceptance, floor_order(), floor_summary(), parse_floor_filename()

### Community 78 - "Code community 78"
Cohesion: 0.21
Nodes (5): ArrayCamera, WebGLAnimation(), onInputSourcesChange(), onSessionEnd(), onSessionEvent()

### Community 80 - "Code community 80"
Cohesion: 0.19
Nodes (3): DirectionalLight, DirectionalLightShadow, OrthographicCamera

### Community 81 - "Code community 81"
Cohesion: 0.20
Nodes (11): dependencies, three@0.181.2, @zxing/browser@0.1.5, name, private, scripts, test:frontend, vendor (+3 more)

### Community 84 - "Code community 84"
Cohesion: 0.27
Nodes (10): addShape(), addUV(), addVertex(), buildLidFaces(), buildSideFaces(), f3(), f4(), getBevelVec() (+2 more)

### Community 87 - "Code community 87"
Cohesion: 0.30
Nodes (11): applyRadius(), azimuth(), correctSeam(), correctUV(), correctUVs(), generateUVs(), getVertexByIndex(), inclination() (+3 more)

### Community 88 - "Code community 88"
Cohesion: 0.32
Nodes (12): deallocateRenderTarget(), getInternalFormat(), getRenderTargetSamples(), onRenderTargetDispose(), rebindTextures(), setupDepthRenderbuffer(), setupDepthTexture(), setupFrameBufferTexture() (+4 more)

### Community 93 - "Code community 93"
Cohesion: 0.22
Nodes (6): CubeTexture, WebGLCubeRenderTarget, WebGLCubeMaps(), get(), mapTextureMapping(), onTextureDispose()

### Community 100 - "Code community 100"
Cohesion: 0.24
Nodes (3): ascSort(), intersect(), Raycaster

### Community 103 - "Code community 103"
Cohesion: 0.20
Nodes (3): ExternalTexture, WebXRDepthSensing, onAnimationFrame()

### Community 104 - "Code community 104"
Cohesion: 0.22
Nodes (6): log(), onContextCreationError(), onContextLost(), onContextRestore(), onXRSessionEnd(), onXRSessionStart()

### Community 106 - "Code community 106"
Cohesion: 0.20
Nodes (5): QuadraticBezier(), QuadraticBezierCurve3, QuadraticBezierP0(), QuadraticBezierP1(), QuadraticBezierP2()

### Community 107 - "Code community 107"
Cohesion: 0.20
Nodes (4): WebGLCapabilities(), WebGLExtensions(), initGLContext(), WebGLUtils()

### Community 108 - "Code community 108"
Cohesion: 0.24
Nodes (6): WebGLRenderList(), getNextRenderItem(), push(), unshift(), WebGLRenderLists(), get()

### Community 110 - "Code community 110"
Cohesion: 0.22
Nodes (4): DataArrayTexture, WebGLArrayRenderTarget, WebGLMorphtargets(), update()

### Community 115 - "Code community 115"
Cohesion: 0.31
Nodes (5): TubeGeometry, generateBufferData(), generateIndices(), generateSegment(), generateUVs()

### Community 116 - "Code community 116"
Cohesion: 0.31
Nodes (7): WebGLRenderTarget, _createRenderTarget(), WebGLShadowMap(), getDepthMaterial(), onMaterialDispose(), renderObject(), VSMPass()

### Community 118 - "Code community 118"
Cohesion: 0.25
Nodes (3): getTrackTypeForValueTypeName(), NumberKeyframeTrack, parseKeyframeTrack()

### Community 121 - "Code community 121"
Cohesion: 0.32
Nodes (5): BufferGeometryLoader, getArrayBuffer(), getInterleavedBuffer(), getTypedArray(), deserializeImage()

### Community 123 - "Code community 123"
Cohesion: 0.25
Nodes (3): CompressedArrayTexture, CompressedCubeTexture, CompressedTexture

### Community 133 - "Code community 133"
Cohesion: 0.43
Nodes (6): arrayNeedsUint32(), WebGLGeometries(), get(), getWireframeAttribute(), onGeometryDispose(), updateWireframeAttribute()

### Community 135 - "Code community 135"
Cohesion: 0.29
Nodes (3): createColorManagement(), LinearToSRGB(), SRGBToLinear()

### Community 139 - "Code community 139"
Cohesion: 0.33
Nodes (3): DataTexture, deserializeImage(), loadImage()

### Community 144 - "Code community 144"
Cohesion: 0.29
Nodes (7): flatten(), setValueM2Array(), setValueM3Array(), setValueM4Array(), setValueV2fArray(), setValueV3fArray(), setValueV4fArray()

### Community 145 - "Code community 145"
Cohesion: 0.33
Nodes (3): WebGLIndexedBufferRenderer(), renderInstances(), renderMultiDrawInstances()

### Community 146 - "Code community 146"
Cohesion: 0.33
Nodes (5): checkpoints_active, connector_mapping, field_status, floors, source_hash

### Community 147 - "Code community 147"
Cohesion: 0.33
Nodes (4): addContour(), Earcut, removeDupEndPts(), ShapeUtils

### Community 150 - "Code community 150"
Cohesion: 0.33
Nodes (3): loadTexture(), CubeTextureLoader, loadTexture()

### Community 152 - "Code community 152"
Cohesion: 0.40
Nodes (4): createElementNS(), ImageUtils, serializeImage(), createCanvas()

### Community 159 - "Code community 159"
Cohesion: 0.47
Nodes (4): WebGLAttributes(), createBuffer(), update(), updateBuffer()

### Community 160 - "Code community 160"
Cohesion: 0.40
Nodes (3): WebGLBufferRenderer(), renderInstances(), renderMultiDrawInstances()

### Community 164 - "Code community 164"
Cohesion: 0.40
Nodes (5): CubicBezier(), CubicBezierP0(), CubicBezierP1(), CubicBezierP2(), CubicBezierP3()

### Community 169 - "Code community 169"
Cohesion: 0.60
Nodes (4): WebGLCubeUVMaps(), get(), isCubeTextureComplete(), onTextureDispose()

### Community 171 - "Code community 171"
Cohesion: 0.83
Nodes (3): onImageError(), onImageLoad(), removeEventListeners()

### Community 174 - "Code community 174"
Cohesion: 0.67
Nodes (3): WebGLObjects(), onInstancedMeshDispose(), update()

## Knowledge Gaps
- **119 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Vector3` connect `Code community 5` to `Code community 0`, `Code community 1`, `Code community 10`, `Code community 141`, `Code community 143`, `Code community 149`, `Code community 25`, `Code community 155`, `Code community 157`, `Code community 30`, `Code community 31`, `Code community 36`, `Code community 38`, `Code community 43`, `Code community 172`, `Code community 173`, `Code community 179`, `Code community 180`, `Code community 58`, `Code community 64`, `Code community 67`, `Code community 68`, `Code community 69`, `Code community 72`, `Code community 78`, `Code community 84`, `Code community 87`, `Code community 115`, `Code community 120`?**
  _High betweenness centrality (0.080) - this node is a cross-community bridge._
- **Should `Code community 0` be split into smaller, more focused modules?**
  _Cohesion score 0.007692307692307693 - nodes in this community are weakly interconnected._
- **Why does `Quaternion` connect `Code community 18` to `Code community 0`, `Code community 25`, `Code community 1`?**
  _High betweenness centrality (0.045) - this node is a cross-community bridge._
- **Should `Code community 1` be split into smaller, more focused modules?**
  _Cohesion score 0.007905138339920948 - nodes in this community are weakly interconnected._
- **Why does `Vector2` connect `Code community 6` to `Code community 0`, `Code community 1`, `Code community 134`, `Code community 10`, `Code community 141`, `Code community 19`, `Code community 25`, `Code community 30`, `Code community 32`, `Code community 167`, `Code community 42`, `Code community 49`, `Code community 180`, `Code community 58`, `Code community 67`, `Code community 69`, `Code community 72`, `Code community 78`, `Code community 84`, `Code community 87`, `Code community 96`, `Code community 110`, `Code community 115`, `Code community 116`, `Code community 124`, `Code community 126`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._
- **Should `Code community 2` be split into smaller, more focused modules?**
  _Cohesion score 0.07890704800817161 - nodes in this community are weakly interconnected._
- **Should `Code community 3` be split into smaller, more focused modules?**
  _Cohesion score 0.11864406779661017 - nodes in this community are weakly interconnected._