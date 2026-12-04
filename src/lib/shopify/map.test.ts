import { describe, expect, it } from 'vitest';
import { ageCode, ageLabel, ageRangeLabel, applyCartDiscounts, applyPromotionOffers, discountBadge, expandProductsByAge, hasSelectableSizeOption, htmlToText, mapProduct, mapShopRules, matchingVariant, productMatchesFilters, productRequiresSizeSelection, productSizeLabels, saleFromOffer, toMinorUnits, variantForSelection } from './map';

describe('shopify product mapping', () => {
  it('keeps photos and video on the same product', () => {
    const product = mapProduct({
      id: 'gid://shopify/Product/1',
      handle: 'sunshine-romper',
      title: 'Sunshine Romper',
      description: 'Soft cotton romper.',
      productType: 'Rompers',
      tags: ['featured', '0-3M', 'Bestseller'],
      availableForSale: true,
      options: [{ name: 'Size', values: ['0-6M', '6-12M'] }],
      media: {
        nodes: [
          { image: { url: 'https://cdn.example/photo.jpg', altText: 'Front' } },
          { sources: [{ url: 'https://cdn.example/clip.mp4', mimeType: 'video/mp4' }], previewImage: { url: 'https://cdn.example/poster.jpg' }, alt: 'Clip' },
        ],
      },
      variants: {
        nodes: [
          {
            id: 'gid://shopify/ProductVariant/1',
            title: '0-6M',
            availableForSale: true,
            quantityAvailable: 4,
            price: { amount: '799.00', currencyCode: 'INR' },
            compareAtPrice: { amount: '999.00', currencyCode: 'INR' },
            selectedOptions: [{ name: 'Size', value: '0-6M' }],
          },
          {
            id: 'gid://shopify/ProductVariant/2',
            title: '6-12M',
            availableForSale: false,
            price: { amount: '799.00', currencyCode: 'INR' },
            selectedOptions: [{ name: 'Size', value: '6-12M' }],
          },
        ],
      },
    });

    expect(product.priceLabel).toBe('₹799');
    expect(product.compareAtPrice).toBe(99900);
    const discounted = applyCartDiscounts([product], [{
      variantId: 'gid://shopify/ProductVariant/1',
      quantity: 1,
      totalAmount: '699.00',
      subtotalAmount: '799.00',
      title: 'Festive offer',
    }]);
    expect(discounted[0]?.price).toBe(69900);
    expect(discounted[0]?.compareAtPrice).toBe(99900);
    expect(discounted[0]?.discountTitle).toBe('Festive offer');
    expect(discountBadge(69900, 99900, 'Festive offer')).toBe('30% off');
    expect(discountBadge(199900, null, '40% OFF')).toBe('40% off');
    expect(saleFromOffer(199900, null, '40% off')).toEqual({
      price: 119900,
      compareAtPrice: 199900,
      discountTitle: '40% off',
    });
    expect(saleFromOffer(199900, null, '30% off').price).toBe(139900);
    const offered = applyPromotionOffers([product], [
      { href: '/products/sunshine-romper', offer: '40% off' },
      { href: '/catalog', offer: 'Up to 40% off' },
    ]);
    expect(offered[0]?.price).toBe(79900);
    expect(offered[0]?.compareAtPrice).toBe(99900);
    expect(offered[0]?.discountTitle).toBe('20% off');
    expect(applyPromotionOffers([product], [{ href: '/catalog', offer: 'Up to 40% off' }])[0]?.discountTitle).toBeNull();
    expect(product.ageRange).toBe('0-3M');
    expect(product.ageRanges).toEqual(['0-3M', '6-12M']);
    expect(product.category).toBe('Romper');
    expect(ageCode('0–3 Months')).toBe('0-3M');
    expect(ageCode('2–3 Years')).toBe('24-36M');
    expect(ageCode('24–30 Months')).toBe('24-30M');
    expect(ageCode('30–36 Months')).toBe('30-36M');
    expect(ageLabel('0-3M')).toBe('0–3 Months');
    expect(ageLabel('6-12M')).toBe('6–12 Months');
    expect(ageLabel('24-30M')).toBe('24–30 Months');
    expect(ageLabel('30-36M')).toBe('30–36 Months');
    expect(ageRangeLabel(['0-3M', '3-6M', '6-12M'])).toBe('0–3 – 6–12 Months');
    expect(ageRangeLabel(['12-18M'])).toBe('12–18 Months');
    expect(productMatchesFilters(product, 'All Ages', 'Romper')).toBe(true);
    expect(productMatchesFilters(product, 'All Ages', 'All Categories')).toBe(true);
    expect(productMatchesFilters(product, '0-3M', 'Romper')).toBe(true);
    expect(productMatchesFilters(product, '12-18M', 'Romper')).toBe(false);
    expect(productMatchesFilters(product, '0-3M', 'Sleepwear')).toBe(false);
    expect(productMatchesFilters(product, 'All Ages', 'Sleepwear')).toBe(false);
    expect(expandProductsByAge([product], 'All Ages')).toEqual([
      { product, ageCode: '' },
    ]);
    expect(expandProductsByAge([product], '0-3M')).toEqual([{ product, ageCode: '0-3M' }]);
    expect(ageCode('0-6M')).toBeNull();
    expect(
      mapProduct({
        id: 'gid://shopify/Product/legacy',
        handle: 'legacy-toddler',
        title: 'Legacy Toddler Tee',
        productType: 'Sets',
        tags: ['24-36M'],
        availableForSale: true,
        options: [{ name: 'Size', values: ['24–36 Months'] }],
        variants: {
          nodes: [{
            id: 'gid://shopify/ProductVariant/legacy',
            title: '24–36 Months',
            availableForSale: true,
            price: { amount: '0.00', currencyCode: 'INR' },
            selectedOptions: [{ name: 'Size', value: '24–36 Months' }],
          }],
        },
      }).ageRanges,
    ).toEqual(['24-30M', '30-36M']);
    expect(
      mapProduct({
        id: 'gid://shopify/Product/size-meta',
        handle: 'size-from-category',
        title: 'Category Size Romper',
        productType: 'Rompers',
        tags: ['0-3M', '18-24M'], // ignored when Category Size metafield is set
        availableForSale: true,
        options: [{ name: 'Size', values: ['6–12 Months'] }],
        sizeMetafield: {
          references: {
            nodes: [
              { handle: '0-3-months', fields: [{ key: 'label', value: '0-3 months' }] },
              { handle: '24-30-months', fields: [{ key: 'label', value: '24-30 months' }] },
            ],
          },
        },
        variants: {
          nodes: [{
            id: 'gid://shopify/ProductVariant/size-meta',
            title: 'Default',
            availableForSale: true,
            price: { amount: '500.00', currencyCode: 'INR' },
            selectedOptions: [],
          }],
        },
      }).ageRanges,
    ).toEqual(['0-3M', '24-30M']);
    expect(ageCode('6-9 months')).toBe('6-12M');
    expect(ageCode('9-12 months')).toBe('6-12M');
    expect(product.featured).toBe(true);
    expect(product.media.map((item) => item.kind)).toEqual(['image', 'video']);
    expect(toMinorUnits('799.00')).toBe(79900);
    expect(matchingVariant(product, { Size: '6-12M' })?.available).toBe(false);
    expect(htmlToText('<p>Returns in 7 days.</p>')).toBe('Returns in 7 days.');
    expect(mapShopRules({
      deliveryFee: { value: ' ₹100 ' },
      returnRule: { value: 'Products can be exchanged within 7 days.' },
      pricesIncludeGst: { value: 'All prices include GST.' },
      cashOnDelivery: { value: '' },
    })).toEqual({
      deliveryFee: '₹100',
      returnPolicy: 'Products can be exchanged within 7 days.',
      pricesIncludeGst: 'All prices include GST.',
      cashOnDelivery: null,
    });
  });

  it('ANDs age (Category Size) with category tags and treats All* as open filters', () => {
    const waistcoat = mapProduct({
      id: 'gid://shopify/Product/sets',
      handle: 'waistcoat-set',
      title: 'Boys Checkered Waistcoat Shirt & Trouser Set',
      productType: 'Sets',
      tags: ['Sets'],
      availableForSale: true,
      sizeMetafield: {
        references: {
          nodes: [
            { handle: '12-18-months', fields: [{ key: 'label', value: '12-18 months' }] },
            { handle: '18-24-months', fields: [{ key: 'label', value: '18-24 months' }] },
            { handle: '24-30-months', fields: [{ key: 'label', value: '24-30 months' }] },
          ],
        },
      },
      variants: {
        nodes: [{
          id: 'gid://shopify/ProductVariant/sets',
          title: 'Default',
          availableForSale: true,
          price: { amount: '1999.00', currencyCode: 'INR' },
          selectedOptions: [],
        }],
      },
    });
    const sleepsuit = mapProduct({
      id: 'gid://shopify/Product/sleep',
      handle: 'sleepsuit',
      title: 'Soft Cotton Sleepsuit',
      productType: 'Sleepwear',
      tags: ['Sleepwear'],
      availableForSale: true,
      sizeMetafield: {
        references: {
          nodes: [{ handle: '0-3-months', fields: [{ key: 'label', value: '0-3 months' }] }],
        },
      },
      variants: {
        nodes: [{
          id: 'gid://shopify/ProductVariant/sleep',
          title: 'Default',
          availableForSale: true,
          price: { amount: '899.00', currencyCode: 'INR' },
          selectedOptions: [],
        }],
      },
    });

    expect(waistcoat.category).toBe('Sets');
    expect(waistcoat.ageRanges).toEqual(['12-18M', '18-24M', '24-30M']);
    expect(sleepsuit.category).toBe('Sleepwear');
    expect(sleepsuit.ageRanges).toEqual(['0-3M']);

    // All Ages + All Categories → everything
    expect(productMatchesFilters(waistcoat, 'All Ages', 'All Categories')).toBe(true);
    expect(productMatchesFilters(sleepsuit, 'All Ages', 'All Categories')).toBe(true);

    // Age only
    expect(productMatchesFilters(waistcoat, '18-24M', 'All Categories')).toBe(true);
    expect(productMatchesFilters(sleepsuit, '18-24M', 'All Categories')).toBe(false);
    expect(productMatchesFilters(sleepsuit, '0-3M', 'All Categories')).toBe(true);

    // Category only
    expect(productMatchesFilters(waistcoat, 'All Ages', 'Sets')).toBe(true);
    expect(productMatchesFilters(sleepsuit, 'All Ages', 'Sets')).toBe(false);

    // Age AND category
    expect(productMatchesFilters(waistcoat, '18-24M', 'Sets')).toBe(true);
    expect(productMatchesFilters(waistcoat, '18-24M', 'Sleepwear')).toBe(false);
    expect(productMatchesFilters(sleepsuit, '0-3M', 'Sleepwear')).toBe(true);
    expect(productMatchesFilters(sleepsuit, '0-3M', 'Sets')).toBe(false);
    expect(productMatchesFilters(waistcoat, '0-3M', 'Sets')).toBe(false);
  });

  it('reads Category Size ages from metafield value GIDs when references are empty', () => {
    const bunny = mapProduct({
      id: 'gid://shopify/Product/bunny',
      handle: 'baby-bunny-checkered-romper-set',
      title: 'Baby Bunny Checkered Romper Set',
      productType: 'Romper',
      tags: ['Romper'],
      availableForSale: true,
      // Storefront shape: value present, references empty (no metaobject scope)
      sizeMetafield: {
        value: JSON.stringify([
          'gid://shopify/Metaobject/428238504021',
          'gid://shopify/Metaobject/428238536789',
          'gid://shopify/Metaobject/428476498005',
          'gid://shopify/Metaobject/428476399701',
          'gid://shopify/Metaobject/428476432469',
          'gid://shopify/Metaobject/428476530773',
          'gid://shopify/Metaobject/428476563541',
        ]),
        references: { nodes: [] },
      },
      variants: {
        nodes: [{
          id: 'gid://shopify/ProductVariant/bunny',
          title: 'Default',
          availableForSale: true,
          price: { amount: '1299.00', currencyCode: 'INR' },
          selectedOptions: [],
        }],
      },
    });

    expect(bunny.category).toBe('Romper');
    expect(bunny.ageRanges).toEqual(['0-3M', '3-6M', '6-12M', '12-18M', '18-24M', '24-30M', '30-36M']);
    expect(productMatchesFilters(bunny, '0-3M', 'Romper')).toBe(true);
    expect(productMatchesFilters(bunny, '18-24M', 'Romper')).toBe(true);
    expect(productMatchesFilters(bunny, '0-3M', 'Sets')).toBe(false);
    expect(hasSelectableSizeOption(bunny)).toBe(false);
    expect(productRequiresSizeSelection(bunny)).toBe(true);
    expect(productSizeLabels(bunny)).toEqual([
      '0–3 Months',
      '3–6 Months',
      '6–12 Months',
      '12–18 Months',
      '18–24 Months',
      '24–30 Months',
      '30–36 Months',
    ]);
  });

  it('shows Size option values as available sizes when variants use Size', () => {
    const product = mapProduct({
      id: 'gid://shopify/Product/sized',
      handle: 'sized',
      title: 'Sized',
      description: '',
      productType: 'Romper',
      tags: [],
      availableForSale: true,
      options: [{ name: 'Size', values: ['6-12 months', '12-18 months'] }],
      variants: {
        nodes: [
          {
            id: 'gid://shopify/ProductVariant/s1',
            title: '6-12 months',
            availableForSale: true,
            price: { amount: '999.00', currencyCode: 'INR' },
            selectedOptions: [{ name: 'Size', value: '6-12 months' }],
          },
          {
            id: 'gid://shopify/ProductVariant/s2',
            title: '12-18 months',
            availableForSale: true,
            price: { amount: '999.00', currencyCode: 'INR' },
            selectedOptions: [{ name: 'Size', value: '12-18 months' }],
          },
        ],
      },
    });

    expect(hasSelectableSizeOption(product)).toBe(true);
    expect(productRequiresSizeSelection(product)).toBe(true);
    expect(productSizeLabels(product)).toEqual(['6-12 months', '12-18 months']);
  });

  it('keeps colour swatches and the matching photo on the same product', () => {
    const product = mapProduct({
      id: 'gid://shopify/Product/color',
      handle: 'checked-romper',
      title: 'Checked romper',
      tags: [],
      availableForSale: true,
      options: [{
        name: 'Color',
        optionValues: [
          { name: 'Navy', swatch: { color: '#1e3a5f' } },
          { name: 'Pink', swatch: { color: '#e7a0b4', image: { previewImage: { url: 'https://cdn.example/pink-swatch.jpg' } } } },
        ],
      }],
      variants: {
        nodes: [
          {
            id: 'gid://shopify/ProductVariant/navy',
            title: 'Navy',
            availableForSale: true,
            price: { amount: '1299.00', currencyCode: 'INR' },
            selectedOptions: [{ name: 'Color', value: 'Navy' }],
            image: { url: 'https://cdn.example/navy.jpg' },
          },
          {
            id: 'gid://shopify/ProductVariant/pink',
            title: 'Pink',
            availableForSale: false,
            price: { amount: '1299.00', currencyCode: 'INR' },
            selectedOptions: [{ name: 'Color', value: 'Pink' }],
            image: { url: 'https://cdn.example/pink.jpg' },
          },
        ],
      },
    });

    expect(product.options[0]?.values).toEqual(['Navy', 'Pink']);
    expect(product.options[0]?.swatches?.[1]).toEqual({
      name: 'Pink',
      swatchColor: '#e7a0b4',
      swatchImage: 'https://cdn.example/pink-swatch.jpg',
    });
    expect(variantForSelection(product, { Color: 'Pink' })?.image).toBe('https://cdn.example/pink.jpg');
    expect(variantForSelection(product, { Color: 'Navy' })?.id).toBe('gid://shopify/ProductVariant/navy');
  });

  it('reads category color entries from Shopify', () => {
    const product = mapProduct({
      id: 'gid://shopify/Product/bunny',
      handle: 'baby-bunny-checkered-romper-set',
      title: 'Baby Bunny Checkered Romper Set',
      tags: [],
      availableForSale: true,
      colorMetafield: {
        value: '["gid://shopify/Metaobject/428477481045","gid://shopify/Metaobject/428477448277"]',
        references: {
          nodes: [
            { handle: 'beige', fields: [{ key: 'label', value: 'Beige' }, { key: 'color', value: '#EAD8AB' }] },
            { handle: 'navy', fields: [{ key: 'label', value: 'Navy' }, { key: 'color', value: '#282099' }] },
          ],
        },
      },
      variants: { nodes: [] },
    });

    expect(product.colors).toEqual([
      { name: 'Beige', hex: '#EAD8AB', stops: ['#EAD8AB'] },
      { name: 'Navy', hex: '#282099', stops: ['#282099'] },
    ]);
  });

  it('does not invent colours from stored ids alone', () => {
    const product = mapProduct({
      id: 'gid://shopify/Product/intuition',
      handle: 'follow-your-intuition-sweatshirt-set',
      title: 'Follow Your Intuition Sweatshirt Set',
      tags: [],
      availableForSale: true,
      colorMetafield: {
        value: '["gid://shopify/Metaobject/430355087445","gid://shopify/Metaobject/430355120213"]',
      },
      variants: { nodes: [] },
    });

    expect(product.colors).toEqual([]);
  });

  it('drops a colour when it is removed from the Shopify entry list', () => {
    const product = mapProduct({
      id: 'gid://shopify/Product/bunny',
      handle: 'baby-bunny-checkered-romper-set',
      title: 'Baby Bunny Checkered Romper Set',
      tags: [],
      availableForSale: true,
      colorMetafield: {
        references: {
          nodes: [
            { handle: 'beige', fields: [{ key: 'label', value: 'Beige' }, { key: 'color', value: '#EAD8AB' }] },
          ],
        },
      },
      variants: { nodes: [] },
    });

    expect(product.colors.map((color) => color.name)).toEqual(['Beige']);
  });

  it('shows only the custom garment colourways when they do not match Shopify colours', () => {
    const product = mapProduct({
      id: 'gid://shopify/Product/intuition',
      handle: 'follow-your-intuition-sweatshirt-set',
      title: 'Follow Your Intuition Sweatshirt Set',
      tags: [],
      availableForSale: true,
      colorMetafield: {
        references: {
          nodes: [
            { handle: 'pink', fields: [{ key: 'label', value: 'Pink' }, { key: 'color', value: '#F4A7C5' }] },
            { handle: 'yellow', fields: [{ key: 'label', value: 'Yellow' }, { key: 'color', value: '#F2C94C' }] },
          ],
        },
      },
      colourwaysMetafield: {
        references: {
          nodes: [
            {
              handle: 'pink-split',
              fields: [
                { key: 'name', value: 'Pink' },
                { key: 'top_colour', value: '#7FDBE8' },
                { key: 'bottom_colour', value: '#F4A7C5' },
              ],
            },
            {
              handle: 'mint-pink',
              fields: [
                { key: 'name', value: 'Mint Pink' },
                { key: 'top_colour', value: '#7FDBE8' },
                { key: 'bottom_colour', value: '#F4A7C5' },
              ],
            },
            {
              handle: 'yellow-aqua',
              fields: [
                { key: 'name', value: 'Yellow Aqua' },
                { key: 'top_color', value: 'F2C94C' },
                { key: 'bottom_color', value: '#7FDBE8' },
              ],
            },
          ],
        },
      },
      variants: { nodes: [] },
    });

    expect(product.colors).toEqual([
      { name: 'Mint Pink', hex: '#7FDBE8', stops: ['#7FDBE8', '#F4A7C5'] },
      { name: 'Yellow Aqua', hex: '#F2C94C', stops: ['#F2C94C', '#7FDBE8'] },
    ]);
  });

  it('applies a colourway to a Shopify colour on any set', () => {
    const product = mapProduct({
      id: 'gid://shopify/Product/bow',
      handle: 'bow-tie-suspender-romper',
      title: 'Bow Tie Suspender Romper',
      tags: [],
      availableForSale: true,
      colorMetafield: {
        references: {
          nodes: [
            { handle: 'sky-blue', fields: [{ key: 'label', value: 'Sky Blue' }, { key: 'color', value: '#9FD4F5' }] },
            { handle: 'mauve', fields: [{ key: 'label', value: 'Mauve' }, { key: 'color', value: '#B5A09A' }] },
          ],
        },
      },
      colourwaysMetafield: {
        references: {
          nodes: [
            {
              handle: 'sky-blue',
              fields: [
                { key: 'name', value: 'Sky Blue' },
                { key: 'top_colour', value: '#9FD4F5' },
                { key: 'bottom_colour', value: '#1E3358' },
              ],
            },
            {
              handle: 'mauve',
              fields: [
                { key: 'name', value: 'Mauve' },
                { key: 'top_colour', value: '#B5A09A' },
                { key: 'bottom_colour', value: '#E6D3C0' },
              ],
            },
          ],
        },
      },
      variants: { nodes: [] },
    });

    expect(product.colors).toEqual([
      { name: 'Sky Blue', hex: '#9FD4F5', stops: ['#9FD4F5', '#1E3358'] },
      { name: 'Mauve', hex: '#B5A09A', stops: ['#B5A09A', '#E6D3C0'] },
    ]);
  });
});
