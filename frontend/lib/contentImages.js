export function slugify(value) {
  return value
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '');
}

const photographicMonuments = new Set([
  'amfiteatre-de-tarraco',
  'aqueducte-de-les-ferreres',
  'sagrada-familia',
]);

export function contentImage(category, name) {
  const slug = slugify(name);
  const extension = category === 'monuments' && photographicMonuments.has(slug) ? 'jpg' : 'svg';
  return `/images/content/${category}/${slug}.${extension}`;
}
