<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:121212,55:16883F,100:1DB954&height=230&section=header&text=SPOTIFY%20%C3%97%20YOUTUBE&fontSize=48&fontColor=FFFFFF&fontAlignY=38&animation=fadeIn&desc=PLAYLIST%20DATA%20%2F%20MEDIA%20AUTOMATION%20%2F%20PYTHON&descSize=15&descAlignY=62" width="100%" alt="Spotify and YouTube playlist automation" />

# Spotify × YouTube Automation

### From playlist metadata to an automated media workflow.

**A Python experiment in REST APIs, track discovery, spreadsheet exports and audio processing.**

[![Python](https://img.shields.io/badge/Python-121212?style=for-the-badge&logo=python&logoColor=FFD43B)](https://www.python.org/)
[![Spotify API](https://img.shields.io/badge/Spotify-Web_API-1DB954?style=for-the-badge&logo=spotify&logoColor=white)](https://developer.spotify.com/)
[![YouTube](https://img.shields.io/badge/YouTube-Search-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://www.youtube.com/)
[![yt-dlp](https://img.shields.io/badge/yt--dlp-121212?style=for-the-badge&logoColor=white)](https://github.com/yt-dlp/yt-dlp)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-121212?style=for-the-badge&logo=ffmpeg&logoColor=1DB954)](https://ffmpeg.org/)
[![Pandas](https://img.shields.io/badge/Pandas-121212?style=for-the-badge&logo=pandas&logoColor=white)](https://pandas.pydata.org/)

[![Stars](https://img.shields.io/github/stars/gothicdream/Automated-Spotify-and-Youtube-to-download-music.?style=flat-square&color=1DB954&labelColor=121212)](https://github.com/gothicdream/Automated-Spotify-and-Youtube-to-download-music./stargazers)
[![Forks](https://img.shields.io/github/forks/gothicdream/Automated-Spotify-and-Youtube-to-download-music.?style=flat-square&color=1DB954&labelColor=121212)](https://github.com/gothicdream/Automated-Spotify-and-Youtube-to-download-music./forks)
[![Last commit](https://img.shields.io/github/last-commit/gothicdream/Automated-Spotify-and-Youtube-to-download-music.?style=flat-square&color=1DB954&labelColor=121212)](https://github.com/gothicdream/Automated-Spotify-and-Youtube-to-download-music./commits/main/)
![Status](https://img.shields.io/badge/status-legacy%20prototype-FF4444?style=flat-square&labelColor=121212)

[Overview](#01--project-overview) · [Architecture](#03--architecture) · [Setup](#06--getting-started) · [Limitations](#08--known-limitations) · [Roadmap](#10--development-roadmap)

</div>

---

## 01 / Project overview

This project explores how an application can connect playlist information, track discovery, spreadsheet reporting and media processing in a single Python script.

The original implementation requests a Spotify access token, follows playlist pagination, combines track names and artists into search strings, and writes those strings to an Excel workbook. It also includes functions for finding a YouTube video and extracting MP3 audio using yt-dlp and FFmpeg.

Spotify is the metadata source, **not the audio source**. The project is a legacy educational prototype rather than an official integration or a production-ready downloader.

<div align="center">

| `02` | `05` | `.xlsx` | `192 kbps` |
| :---: | :---: | :---: | :---: |
| Platforms | Python packages | Metadata export | MP3 target |

<sub>These describe the source configuration, not tested throughput, source quality or download success.</sub>

</div>

> [!IMPORTANT]
> Review the platform terms before using this project. Spotify's API policies prohibit facilitating downloads of Spotify content or stream ripping. YouTube also restricts downloading content except as authorized. The original script does not verify media rights or platform permissions. Do not run its combined download workflow against ordinary commercial playlists. Use synthetic metadata and media you own or are explicitly authorized to download, in ways permitted by the relevant services. A safer design separates playlist analysis from independent, authorized local media processing.

## 02 / Core capabilities

| Component | Role in the original prototype |
| :--- | :--- |
| 🔐 **API authentication** | Requests an app access token through the client credentials grant. |
| 🎵 **Playlist ingestion** | Reads accessible playlist entries and extracts track and artist names. |
| 🔁 **Recursive pagination** | Follows the response's next-page link to accumulate track records. |
| 📊 **Excel reporting** | Creates `songs_list.xlsx` using Pandas and openpyxl, then reads it back. |
| 🔎 **Track discovery** | Requests one YouTube search result for each supplied search string. |
| 🎧 **Audio processing** | Configures yt-dlp and FFmpeg to produce MP3 files at a nominal 192 kbps target. |

## 03 / Architecture

### Original workflow — source-level design

```mermaid
flowchart TD
    A["Spotify app credentials"] --> B["Access token"]
    B --> C["Playlist API"]
    C --> D["Read page and extract track / artist"]
    D --> E{"Next page?"}
    E -->|Yes| C
    E -->|No| F["Pandas DataFrame"]
    F --> G["songs_list.xlsx"]
    G --> H["Read workbook"]
    H -. Intended downstream stage .-> I["YouTube search"]
    I --> J["First candidate URL"]
    J --> K["yt-dlp + FFmpeg"]
    K --> L["MP3 output"]

    classDef spotify fill:#16883F,color:#FFFFFF,stroke:#1DB954,stroke-width:2px;
    classDef data fill:#202629,color:#FFFFFF,stroke:#748078;
    classDef youtube fill:#A81919,color:#FFFFFF,stroke:#FF4444,stroke-width:2px;
    class A,B,C,D,E spotify;
    class F,G,H data;
    class I,J,K,L youtube;
```

The diagram describes the original code's intent, not an authorization check or an execution-tested pipeline. The final lines of the GitHub source preview were truncated during review.

### Recommended separation for future development

```mermaid
flowchart LR
    A["Authorized metadata API"] --> B["Metadata validation"] --> C["Catalog report"]
    D["Independent, authorized local media"] --> E["Local conversion"] --> F["Media library"]
    classDef green fill:#16883F,color:#FFFFFF,stroke:#1DB954;
    classDef dark fill:#202629,color:#FFFFFF,stroke:#748078;
    class A,B,C green;
    class D,E,F dark;
```

This proposed architecture keeps catalog data processing independent of media acquisition. It is not implemented in the current repository.

## 04 / Technology stack

| Layer | Technology | Responsibility |
| :--- | :--- | :--- |
| Language | [Python](https://www.python.org/) | Workflow orchestration |
| Authentication & metadata | [Spotify Web API](https://developer.spotify.com/documentation/web-api) | App authentication and playlist information |
| HTTP client | [Requests](https://requests.readthedocs.io/) | HTTP requests and JSON responses |
| Search | [youtube-search-python](https://pypi.org/project/youtube-search-python/) | Search candidate discovery |
| Data processing | [Pandas](https://pandas.pydata.org/) | Tabular metadata manipulation |
| Spreadsheet I/O | [openpyxl](https://openpyxl.readthedocs.io/) | XLSX serialization |
| Media tooling | [yt-dlp](https://github.com/yt-dlp/yt-dlp) | Original media retrieval component |
| Audio tooling | [FFmpeg](https://ffmpeg.org/) | Audio extraction and conversion |

## 05 / Repository structure

```text
Automated-Spotify-and-Youtube-to-download-music./
├── README.md
└── Youtube downloader from spotify GIT.py
```

The source repository is intentionally compact. The following are potential runtime artifacts, not tracked repository files:

```text
songs_list.xlsx
<track name> by <artist names>.mp3
```

### Source walkthrough

| Function / stage | Input | Output |
| :--- | :--- | :--- |
| `get_access_token` | App credentials | Access token |
| `get_playlist_tracks_recursive` | Playlist ID, token, optional page URL | List of track/artist strings |
| Spreadsheet stage | Track strings | Excel workbook and reloaded list |
| `search_youtube` | Search string | First candidate URL, or `None` |
| `download_audio` | Video URL and output name | Configured MP3 processing |

## 06 / Getting started

> [!WARNING]
> This is a legacy script. Spotify has changed playlist endpoints and access rules, and the third-party search package may have compatibility issues. Setup below prepares a source-review environment; it does not establish that the full workflow is currently functional or permitted.

### 1. Clone the repository

```bash
git clone https://github.com/gothicdream/Automated-Spotify-and-Youtube-to-download-music..git spotify-youtube-automation
cd spotify-youtube-automation
```

The two dots before `git` are intentional: the repository name itself ends with a period. The explicit local directory name also avoids a trailing-dot folder name on Windows.

### 2. Create an isolated Python environment

```bash
python -m venv .venv
```

**Windows PowerShell**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
source .venv/bin/activate
```

### 3. Install the dependencies for source review and isolated tests

```bash
python -m pip install requests youtube-search-python yt-dlp pandas openpyxl
```

The original script also expects FFmpeg for audio conversion. Install it from the [official FFmpeg download page](https://ffmpeg.org/download.html) if testing conversion on independently authorized local audio.

```bash
ffmpeg -version
python -m pip check
```

No pinned dependency manifest is currently present. Package versions are not validated together.

### 4. Inspect the original configuration

The source contains placeholders named `client_id`, `client_secret`, and `playlist_id`. Never commit real credentials. For future metadata-only development, review the [Spotify developer dashboard](https://developer.spotify.com/dashboard) and [authentication documentation](https://developer.spotify.com/documentation/web-api/concepts/authorization), and store secrets in environment variables or an approved secrets manager.

Do not put credentials into a combined media acquisition pipeline without first establishing that the integration is allowed by both platforms.

### 5. Review the entry point without running the network workflow

The original entry point is `Youtube downloader from spotify GIT.py`. It includes top-level network operations, so importing it can trigger requests. Inspect it first and separate its functions into testable modules before importing or executing it.

A syntax-only check can be performed without executing the script's network calls:

## Troubleshooting

- Ensure all required Python dependencies are installed.
- Verify your Spotify API credentials.
- Make sure FFmpeg is installed and accessible from your system PATH.
- Check your internet connection before downloading.

```bash
python -m py_compile "Youtube downloader from spotify GIT.py"
```

This checks Python syntax only, not API compatibility, authorization or correctness.

## 07 / Output format

### Spreadsheet export

The workbook is a single-column list of track and artist strings. Illustrative synthetic data:

| 0 |
| :--- |
| Example Track A by Example Artist |
| Example Track B by Example Artist |
| Example Track C by Example Artist |

The workbook does not currently store separate artist fields, track IDs, canonical URLs, album metadata, duration, matching confidence or a download status column.

### Audio configuration

| Setting | Configured value |
| :--- | :--- |
| Container / codec target | MP3 |
| Quality target | 192 kbps |
| Naming convention | Track string plus extension |

A target encoding bitrate does not guarantee the quality of the source audio. The code does not establish that a search result is the correct recording or that it may be downloaded.

## 08 / Known limitations

| Issue | Engineering implication |
| :--- | :--- |
| Legacy playlist API | The code calls `/playlists/{id}/tracks`; newer Spotify documentation uses `/playlists/{id}/items`. Review the applicable access mode and response schema. |
| App-only authorization | Access depends on app permissions and Spotify's current playlist rules; public visibility alone is not sufficient. |
| First-result matching | A candidate may be a cover, remix, live performance or unrelated upload. |
| No rights validation | The original code does not check content licenses or platform permissions. |
| Limited error handling | Authentication failures, malformed JSON and rate limiting are not explicitly handled in the inspected functions. |
| Recursive pagination | Iterative pagination would avoid accumulating call-stack depth. |
| Output naming | Track-derived filenames may collide or contain invalid filesystem characters. |
| External package compatibility | The unofficial search package and other dependencies may fail as upstream services change. |

See Spotify's [February 2026 Web API changelog](https://developer.spotify.com/personal/documentation/web-api/references/changes/february-2026) and [playlist items reference](https://developer.spotify.com/personal/documentation/web-api/reference/get-playlists-items) before modifying the metadata component. These are compatibility considerations, not fixes already implemented here.

## 09 / What this project demonstrates

- Integrating a REST API and handling bearer-token authentication.
- Processing nested JSON and paginated responses.
- Converting structured data into a portable spreadsheet.
- Separating external search, data processing and media tooling responsibilities.
- Identifying reliability, security and platform-compliance gaps in an early automation prototype.

## 10 / Development roadmap

| Milestone | Status |
| :--- | :---: |
| App authentication and playlist ingestion | Implemented in source (legacy) |
| Recursive pagination and track extraction | Implemented in source (legacy) |
| Excel export and readback | Implemented in source |
| Search and MP3 processing functions | Present in source preview |
| Separate metadata and authorized media workflows | Planned |
| Review platform permissions and permitted use cases | Planned |
| Modern Spotify endpoint and schema migration | Planned |
| Environment-based secrets and configuration | Planned |
| Request timeouts and rate-limit handling | Planned |
| Structured catalog with source links and IDs | Planned |
| Synthetic fixtures and unit tests | Planned |
| Pin and test dependencies | Planned |
| CLI for metadata reporting | Planned |

## 11 / Responsible use & licensing

This is an independent educational project, not affiliated with or endorsed by Spotify or YouTube. Their names identify the services explored in the source code.

- Review the [Spotify Developer Terms](https://developer.spotify.com/terms) and [YouTube Terms of Service](https://www.youtube.com/t/terms).
- Do not use this project to bypass access controls, download unauthorized copyrighted media, or violate platform policies.
- A copyright license alone may not authorize a particular method of accessing or downloading a service's content.
- Keep credentials private and avoid committing generated files that contain private information.
- No separate project license was visible in the inspected repository listing. Do not assume permission to redistribute the source beyond applicable rights and platform terms.

## 12 / Author & contributions

<div align="center">

**gothicdream**

*Python · API Integration · Data Engineering · Automation*

[![GitHub](https://img.shields.io/badge/GitHub-gothicdream-121212?style=for-the-badge&logo=github&logoColor=white)](https://github.com/gothicdream)
[![Issues](https://img.shields.io/badge/Feedback-Open_an_issue-1DB954?style=for-the-badge&logo=github&logoColor=white)](https://github.com/gothicdream/Automated-Spotify-and-Youtube-to-download-music./issues)

If this project helped you understand APIs and automation, consider leaving a star.

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:121212,65:16883F,100:1DB954&height=110&section=footer" width="100%" alt="Green waveform footer" />

</div>
