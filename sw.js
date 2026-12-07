/* 몽글 운세방 서비스워커
 * - 앱 껍데기(index.html, 아이콘, 매니페스트)를 미리 캐시해 오프라인에서도 열리게 함
 * - 문서 요청은 네트워크 우선(최신 코드가 먼저), 실패 시 캐시로 폴백
 * - 그 외 정적 파일은 캐시 우선 + 백그라운드 갱신
 */
const VERSION = 'mongle-v3';
const SHELL = [
  './',
  './index.html',
  './manifest.json',
  './icon-192.png',
  './icon-512.png',
  './apple-touch-icon.png',
  './favicon-32.png'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    (async () => {
      const cache = await caches.open(VERSION);
      // 일부 파일이 없어도 설치는 실패하지 않게 개별 처리
      await Promise.all(
        SHELL.map((url) =>
          cache.add(new Request(url, { cache: 'reload' })).catch(() => null)
        )
      );
      await self.skipWaiting();
    })()
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    (async () => {
      const keys = await caches.keys();
      await Promise.all(keys.filter((k) => k !== VERSION).map((k) => caches.delete(k)));
      await self.clients.claim();
    })()
  );
});

self.addEventListener('message', (event) => {
  if (event.data === 'SKIP_WAITING') self.skipWaiting();
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;

  const url = new URL(req.url);
  const sameOrigin = url.origin === self.location.origin;

  // 문서(HTML): 네트워크 우선, 오프라인이면 캐시
  if (req.mode === 'navigate' || (sameOrigin && req.destination === 'document')) {
    event.respondWith(
      (async () => {
        try {
          const fresh = await fetch(req);
          const cache = await caches.open(VERSION);
          cache.put('./index.html', fresh.clone()).catch(() => {});
          return fresh;
        } catch (e) {
          const cached = (await caches.match('./index.html')) || (await caches.match('./'));
          return (
            cached ||
            new Response('오프라인 상태예요. 인터넷에 연결한 뒤 다시 열어 주세요.', {
              status: 503,
              headers: { 'Content-Type': 'text/plain; charset=utf-8' }
            })
          );
        }
      })()
    );
    return;
  }

  // 같은 출처 정적 파일: 캐시 우선
  if (sameOrigin) {
    event.respondWith(
      (async () => {
        const cached = await caches.match(req);
        if (cached) {
          fetch(req)
            .then(async (res) => {
              if (res && res.ok) {
                const cache = await caches.open(VERSION);
                cache.put(req, res.clone());
              }
            })
            .catch(() => {});
          return cached;
        }
        try {
          const res = await fetch(req);
          if (res && res.ok) {
            const cache = await caches.open(VERSION);
            cache.put(req, res.clone());
          }
          return res;
        } catch (e) {
          return new Response('', { status: 504 });
        }
      })()
    );
  }
});
