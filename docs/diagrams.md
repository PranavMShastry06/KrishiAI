# Krishi AI diagrams

## Persistent data

The optional server stores SCANS. The Android account database stores MEMBERS and FEEDBACK. LOCAL_SCAN represents private files partitioned by account, with shared guest files outside member folders. The following diagram shows the logical relationship to files. The file entries are outside SQLite.

```mermaid
erDiagram
    MEMBERS {
        integer id PK
        string handle UK
        string name
        string salt
        blob verifier
        string session UK
    }
    FEEDBACK {
        integer owner FK
        string scan
    }
    MEMBERS ||--o{ FEEDBACK : flags
    MEMBERS ||--o{ LOCAL_SCAN : owns
    LOCAL_SCAN {
        string uuid PK
        string crop
        string created_at
        string status
    }
    SCANS {
        integer id PK
        string crop
        string pest
        string damage_type
        float confidence
        string image_path
        string recommendation
        string language
        string status
        datetime created_at
    }
    SCANS }o--o| PHOTO : references
    PHOTO ||--o| OVERLAY : explains
```

## Use cases

```mermaid
flowchart LR
    farmer[Farmer] --> select([Select language and crop])
    farmer --> access([Sign in locally or use guest])
    access --> importShared([Copy guest records explicitly])
    farmer --> scan([Submit a photograph])
    scan --> phone[On-device CPU model]
    phone --> privateFiles[(Private photo and JSON)]
    history --> privateFiles
    farmer --> history([Search previous scans])
    farmer --> report([Read, hear or share report])
    farmer --> weather([Request forecast])
    farmer --> shops([Find shops])
    scan --> server[Private CPU server]
    history --> server
    weather --> meteo[Open-Meteo]
    shops --> osm[Overpass]
    shops --> maps[External maps]
```

## Server scan sequence

```mermaid
sequenceDiagram
    actor Farmer
    participant App as Flutter
    participant API as FastAPI
    participant Model as CPU classifier
    participant DB as SQLite
    Farmer->>App: Select crop and photo
    App->>API: POST /scan/
    alt Invalid input
        API-->>App: Reject request
    else Valid input
        API->>API: Normalize and save JPEG
        alt Model available
            API->>Model: Evaluate image
            Model-->>API: Accepted or uncertain
        else No deployment
            API->>API: Mark unsupported
        end
        API->>DB: Commit scan
        API-->>App: Return scan ID and result
        opt Explanation available
            App->>API: GET /history/{id}/explanation
            API-->>App: Grad-CAM JPEG
        end
    end
```

Open this file in a Markdown viewer with Mermaid support. The [offline slides](presentation.html) include a simplified architectural view. The [rehearsal guide](rehearsal.md) explains how to walk through the system.

## 1. System architecture

The phone offers local CPU inference or an explicit private server connection. The sequence and flow below describe server mode. Local storage uses per-scan folders.

```mermaid
flowchart LR
    subgraph Android
        U[Farmer] --> Login[Language and account]
        Login -->|Guest| A[Flutter dashboard]
        Login -->|Register or sign in| Verify[PBKDF2 verifier]
        Verify <--> Members[(SQLite members and feedback)]
        Verify --> Secret[Platform secure session]
        Secret --> A
        C[Camera or gallery] --> A
        A <--> V[Android speech services]
        A --> D[Save or share text or PDF]
        A --> K[Android field channel]
        K --> O[ONNX Runtime CPU]
        O --> LocalGate[Tea backing, similarity and score gates]
        LocalGate --> LocalFiles[(Private scan folders)]
        LocalFiles --> A
    end
    subgraph Laptop
        B[FastAPI and Uvicorn] --> P[Pillow image checks]
        P --> M[PyTorch CPU inference]
        W[(Local crop checkpoints)] --> M
        M --> G[Score and similarity checks]
        G --> R[Symptom and possible cause]
        R --> B
        B <--> H[(SQLite history)]
        P --> F[(Stored photos and overlays)]
        M --> F
        F --> B
    end
    A <-->|USB reverse on port 8000| B
    A -->|On request| E[Open-Meteo and Overpass]
    A -->|External action| N[Google Maps]
```

SQLite holds metadata. Photos and possible Grad-CAM overlays live on disk. Keep the unauthenticated API on a trusted private connection.

## 2. Scan data flow

An invalid upload yields an HTTP error. For a valid image, the API stores the result including any abstention. A missing or rejected model produces no pest attribution.

```mermaid
flowchart TD
    A["POST /scan/ with crop, language and photo"] --> B{Valid fields and image?}
    B -->|No| E[Reject request]
    B -->|Yes| C[Orient, convert to RGB and store JPEG]
    C --> D{Crop model loaded?}
    D -->|No| U[Unsupported]
    D -->|Yes| Q{Size and contrast pass?}
    Q -->|No| X[Uncertain]
    Q -->|Yes| M[Normalize 224 by 224 input]
    M --> F[CPU classifier and Grad-CAM calculation]
    F --> T{Similarity and score pass?}
    T -->|No| X
    T -->|Yes| L[Accepted symptom and guidance]
    L --> K{Damage label?}
    K -->|Yes| I[Attach possible pest]
    K -->|No| J[Healthy or non-insect control]
    I --> O[Save overlay if activation is positive]
    J --> O
    U --> S[Persist scan metadata]
    X --> S
    O --> S
    S -->|Commit succeeds| R[Return scan ID and result]
    S -->|Commit fails| Z[Rollback and remove generated files]
```

## 3. Application workflow

The user can review scans later, switch languages and open optional utilities from the dashboard.

```mermaid
flowchart LR
    A[Choose language] --> Account[Local login or guest] --> B[Dashboard]
    B --> C[Choose crop]
    C --> P[Photo options]
    P --> D[Camera or gallery]
    D -->|Cancel| P
    B -->|Local photo first| D
    D -->|Confirm crop| Q[Android quality gates and ONNX]
    Q -->|Save to scoped history| F
    D -->|Guest server option| E[Upload to private API]
    E -->|Invalid image or network error| D
    E -->|Stored result| F[Localized report]
    B --> H[Scan history]
    H --> F
    F -->|Completed| G[Symptom, guidance and optional Grad-CAM]
    F -->|Uncertain| I[Retake or seek expert review]
    F -->|Unsupported| J[Explain model availability]
    F --> K[Read aloud, save or share]
    B --> L[Request location]
    L -->|Allowed| M[Weather or farm supplier search]
    L -->|Denied| B
    M -->|User selects map action| N[External search or directions]
```

## 4. Evidence before deployment

```mermaid
flowchart LR
    A[Original images] --> B{Rights and labels reviewed?}
    B -->|No| C[Hold out of training]
    B -->|Yes| D[Screen duplicates and verify controls]
    D --> E[Assign disjoint index groups]
    E --> F[Train with augmented views]
    E --> V[Validation panel]
    F --> S[Choose classifier and rejection settings]
    V --> S
    E --> T[Test panel]
    T --> R[Measure raw matches, coverage and damage alerts]
    S --> R
    R --> G{Evidence sufficient for pilot?}
    G -->|No| C
    G -->|Yes| P[Private experimental checkpoint]
    P --> H[Replay all test rows through HTTP]
```

Index groups do not establish independent fields. The soybean temperature adjustment was selected on validation data after low coverage became apparent, then checked on the same test panel. The result is exploratory.
