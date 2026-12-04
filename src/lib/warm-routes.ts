const pages: Record<string, () => Promise<unknown>> = {
  '/catalog': () => import('@/pages/catalog'),
  '/shop': () => import('@/pages/catalog'),
  '/about': () => import('@/pages/about'),
  '/contact': () => import('@/pages/contact'),
  '/lookbook': () => import('@/pages/lookbook'),
  '/cart': () => import('@/pages/cart'),
  '/sign-in': () => import('@/pages/sign-in'),
  '/sign-up': () => import('@/pages/sign-in'),
  '/faq': () => import('@/pages/faq'),
  '/privacy-policy': () => import('@/pages/privacy-policy'),
  '/terms-of-use': () => import('@/pages/terms-of-use'),
  '/checkout/success': () => import('@/pages/checkout/success'),
  '/checkout/cancel': () => import('@/pages/checkout/cancel'),
  '/products': () => import('@/pages/product'),
};

const started = new Set<string>();

function pathnameOf(href: string) {
  try {
    const path = new URL(href, 'https://bsbasil.vercel.app').pathname;
    return path.length > 1 && path.endsWith('/') ? path.slice(0, -1) : path;
  } catch {
    return '';
  }
}

/** Download a route's code, and its page data, before the click paints a spinner. */
export function warmPath(href: string) {
  const path = pathnameOf(href);
  const key = path.startsWith('/products/') ? '/products' : path;
  const load = pages[key];
  if (!load || started.has(key)) return;
  started.add(key);
  void load();
  if (key === '/about' || key === '/contact' || key === '/catalog' || key === '/shop') {
    void import('@/lib/shopify/storefront').then((shop) => {
      if (key === '/about') return shop.loadAboutPage();
      if (key === '/contact') return shop.loadContactPage();
      return shop.loadCatalog();
    });
  }
}

export function warmRoutes() {
  Object.keys(pages).forEach((path) => warmPath(path));
}

export function warmLinkIntent(event: Event) {
  const node = event.target;
  if (!(node instanceof Element)) return;
  const link = node.closest('a');
  const href = link?.getAttribute('href');
  if (!href || href.startsWith('#') || href.startsWith('mailto:') || href.startsWith('tel:')) return;
  warmPath(href);
}
