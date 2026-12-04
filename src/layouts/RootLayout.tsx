import { Helmet } from '@dr.pogodin/react-helmet';
import { Suspense, useEffect, type ReactElement } from 'react';
import { ScrollRestoration } from 'react-router';

import HomepageSameAsJsonLd from '@/components/HomepageSameAsJsonLd';
import HeadlineMotion from '@/components/motion/HeadlineMotion';
import SmoothScroll from '@/components/motion/SmoothScroll';
import Footer from '@/layouts/parts/Footer';
import Header from '@/layouts/parts/Header';
import Website from '@/layouts/Website';
import { AuthProvider } from '@/contexts/auth-context';
import { CartProvider } from '@/contexts/cart-context';
import { whenAwake } from '@/lib/page-scroll';
import { warmLinkIntent, warmRoutes } from '@/lib/warm-routes';
import Spinner from '@/components/Spinner';

interface RootLayoutProps {
  children: ReactElement;
}

export default function RootLayout({ children }: RootLayoutProps) {
  useEffect(() => {
    // A finger or pointer starts the next page before the click. A timed
    // prefetch during first paint was competing with the hero image.
    const options = { capture: true, passive: true } as const;
    window.addEventListener('touchstart', warmLinkIntent, options);
    window.addEventListener('pointerdown', warmLinkIntent, options);
    window.addEventListener('mouseover', warmLinkIntent, options);
    const cancelAwake = whenAwake(warmRoutes);
    return () => {
      cancelAwake();
      window.removeEventListener('touchstart', warmLinkIntent, options);
      window.removeEventListener('pointerdown', warmLinkIntent, options);
      window.removeEventListener('mouseover', warmLinkIntent, options);
    };
  }, []);

  return (
    <AuthProvider>
    <CartProvider>
      <Website>
        <Helmet>
          <title>Bsbasil — Soft, Safe Baby Clothes for Ages 0–3</title>
          <meta name="description" content="Bsbasil makes soft, safe clothing for babies and toddlers aged 0–3. Shop rompers, sets, sleepwear, winter wear and accessories." />
          <meta property="og:site_name" content="Bsbasil" />
          <meta property="og:image" content="https://bsbasil.com/og-image.png" />
          <meta property="og:image:secure_url" content="https://bsbasil.com/og-image.png" />
          <meta property="og:image:type" content="image/png" />
          <meta property="og:image:width" content="1200" />
          <meta property="og:image:height" content="630" />
          <meta property="og:image:alt" content="Bsbasil — Soft, Safe Baby Clothes for Ages 0–3" />
          <meta name="twitter:card" content="summary_large_image" />
          <meta name="twitter:site" content="@bsbasil" />
          <meta name="twitter:image" content="https://bsbasil.com/og-image.png" />
          <meta name="twitter:image:alt" content="Bsbasil — Soft, Safe Baby Clothes for Ages 0–3" />
        </Helmet>
        <HomepageSameAsJsonLd />
        <ScrollRestoration />
        <HeadlineMotion />
        <SmoothScroll>
          <>
            <Header />
            <div id="content" className="min-w-0 flex-1 overflow-x-clip">
              <Suspense fallback={<div className="flex justify-center py-24"><Spinner /></div>}>
                {children}
              </Suspense>
            </div>
            <Footer />
          </>
        </SmoothScroll>
      </Website>
    </CartProvider>
    </AuthProvider>
  );
}
