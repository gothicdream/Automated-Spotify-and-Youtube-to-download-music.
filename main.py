"""Export Spotify playlist metadata and YouTube search candidates to Excel."""
import argparse
import html
import os
import re
import secrets
from pathlib import Path
from urllib.parse import urlparse

import requests
import pandas as pd
from dotenv import load_dotenv
from tqdm import tqdm
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / 'output' / 'songs_list.xlsx'
COLUMNS = ['spotify_id', 'song_name', 'artists', 'album', 'duration_seconds',
           'spotify_url', 'youtube_title', 'youtube_url', 'status']
load_dotenv(ROOT / '.env')


def make_session():
    session = requests.Session()
    session.mount('https://', HTTPAdapter(max_retries=Retry(
        total=3, backoff_factor=1, status_forcelist=[500, 502, 503, 504],
        allowed_methods=['GET'], raise_on_status=False)))
    return session


def extract_playlist_id(value):
    value = value.strip()
    if re.fullmatch(r'[A-Za-z0-9]{22}', value):
        return value
    if re.fullmatch(r'spotify:playlist:[A-Za-z0-9]{22}', value):
        return value.rsplit(':', 1)[-1]
    parsed = urlparse(value)
    if parsed.scheme == 'https' and parsed.hostname == 'open.spotify.com':
        match = re.search(r'/playlist/([A-Za-z0-9]{22})/?$', parsed.path)
        if match:
            return match.group(1)
    raise ValueError('Enter a valid Spotify playlist URL, URI or ID.')


def required_env(name):
    value = os.getenv(name, '').strip()
    if not value or value.startswith('YOUR_'):
        raise ValueError(f'Set {name} in your .env file.')
    return value


def create_spotify_auth():
    from spotipy.oauth2 import SpotifyOAuth
    return SpotifyOAuth(
        client_id=required_env('SPOTIPY_CLIENT_ID'),
        client_secret=required_env('SPOTIPY_CLIENT_SECRET'),
        redirect_uri=required_env('SPOTIPY_REDIRECT_URI'),
        scope='playlist-read-private playlist-read-collaborative',
        state=secrets.token_urlsafe(32),
        cache_path=str(ROOT / '.spotify_cache'),
        requests_timeout=30, open_browser=True,
    )


def parse_tracks(entries, seen):
    tracks = []
    for entry in entries:
        if not isinstance(entry, dict) or entry.get('is_local'):
            continue
        track = entry.get('item') or entry.get('track')
        if not track or track.get('type') != 'track' or track.get('is_local'):
            continue
        track_id = track.get('id')
        if not track_id or track_id in seen:
            continue
        seen.add(track_id)
        tracks.append({
            'spotify_id': track_id,
            'song_name': track.get('name') or '',
            'artists': ', '.join(a.get('name', '') for a in (track.get('artists') or [])),
            'album': (track.get('album') or {}).get('name', ''),
            'duration_seconds': round((track.get('duration_ms') or 0) / 1000),
            'spotify_url': f'https://open.spotify.com/track/{track_id}',
            'youtube_title': '', 'youtube_url': '', 'status': 'Not searched',
        })
    return tracks


def get_playlist_tracks(playlist_id, auth, session):
    url = f'https://api.spotify.com/v1/playlists/{playlist_id}/items'
    params = {'limit': 50}
    tracks, seen, visited = [], set(), set()
    while url:
        if url in visited:
            raise RuntimeError('Spotify returned a repeated pagination URL.')
        parsed = urlparse(url)
        if parsed.scheme != 'https' or parsed.netloc != 'api.spotify.com':
            raise RuntimeError('Unexpected Spotify pagination URL.')
        visited.add(url)
        token = auth.get_access_token(as_dict=False, check_cache=True)
        response = session.get(url, headers={'Authorization': f'Bearer {token}'},
                               params=params, timeout=30)
        if response.status_code == 401:
            raise RuntimeError('Spotify authentication failed. Delete .spotify_cache and sign in again.')
        if response.status_code in (403, 404):
            raise RuntimeError(f'Spotify HTTP {response.status_code}: check playlist ID, visibility and app access. Spotify-owned playlists may be restricted.')
        if response.status_code == 429:
            raise RuntimeError('Spotify rate limit reached. Retry after ' + response.headers.get('Retry-After', 'the specified interval') + ' seconds.')
        if not response.ok:
            raise RuntimeError(f'Spotify HTTP {response.status_code}.')
        data = response.json()
        tracks.extend(parse_tracks(data.get('items') or [], seen))
        print(f'Unique tracks collected: {len(tracks)}')
        url, params = data.get('next'), None
    return tracks


def search_youtube(song_name, artists, api_key, session):
    result = {'youtube_title': '', 'youtube_url': '', 'status': 'Not found'}
    try:
        response = session.get('https://www.googleapis.com/youtube/v3/search', params={
            'part': 'snippet', 'q': f'{song_name} {artists} official audio',
            'type': 'video', 'maxResults': 1, 'key': api_key}, timeout=30)
        if not response.ok:
            result['status'] = f'YouTube HTTP {response.status_code}'
            return result
        items = response.json().get('items') or []
        if items:
            video = items[0]
            video_id = video['id']['videoId']
            result.update(youtube_title=html.unescape(video['snippet']['title']),
                          youtube_url=f'https://www.youtube.com/watch?v={video_id}',
                          status='Candidate found')
    except (requests.RequestException, ValueError, KeyError):
        result['status'] = 'Search error'
    return result


def safe_excel(value):
    # External metadata must not become executable spreadsheet formulas.
    if isinstance(value, str) and value.lstrip().startswith(('=', '+', '-', '@')):
        return "'" + value
    if isinstance(value, str):
        return re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f]', '', value)
    return value


def save_to_excel(tracks, path=OUTPUT):
    path.parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame([{key: safe_excel(val) for key, val in row.items()}
                       for row in tracks], columns=COLUMNS)
    with pd.ExcelWriter(path, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Songs', index=False)
        ws = writer.sheets['Songs']
        ws.freeze_panes = 'A2'
        ws.auto_filter.ref = ws.dimensions
        for col, width in zip('ABCDEFGHI', [26, 40, 35, 35, 20, 55, 50, 55, 25]):
            ws.column_dimensions[col].width = width
    print(f'Report saved: {path}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--playlist', help='Spotify playlist URL or ID; overrides .env')
    parser.add_argument('--spotify-only', action='store_true', help='Skip YouTube lookup')
    parser.add_argument('--max-searches', type=int, default=100, help='Maximum YouTube requests per run')
    args = parser.parse_args()
    if args.max_searches < 0:
        parser.error('--max-searches cannot be negative')
    playlist_id = extract_playlist_id(args.playlist or required_env('SPOTIFY_PLAYLIST_URL'))
    key = None if args.spotify_only else required_env('YOUTUBE_API_KEY')
    auth = create_spotify_auth()
    with make_session() as session:
        tracks = get_playlist_tracks(playlist_id, auth, session)
        save_to_excel(tracks)
        if key:
            try:
                for track in tqdm(tracks[:args.max_searches], desc='Finding songs', unit='song'):
                    track.update(search_youtube(track['song_name'], track['artists'], key, session))
                    if track['status'] in ('YouTube HTTP 400', 'YouTube HTTP 401', 'YouTube HTTP 403', 'YouTube HTTP 429'):
                        print('\nYouTube rejected requests. Stopping further searches; check API key, access or quota.')
                        break
            finally:
                save_to_excel(tracks)
        print(f'Total unique tracks: {len(tracks)}')
        print(f'YouTube candidates: {sum(t["status"] == "Candidate found" for t in tracks)}')


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\nCancelled.')
        raise SystemExit(130)
    except Exception as exc:
        # Request exception URLs can include API keys, so avoid printing them.
        print('Network request failed.' if isinstance(exc, requests.RequestException) else f'Error: {exc}')
        raise SystemExit(1)
