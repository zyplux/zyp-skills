import { expect, test } from './tooling.ts';

test('t1.1.1 ESLint accepts formatted TypeScript and rejects explicit any', async ({ lintFormattedSource }) => {
  expect(await lintFormattedSource('export const loadName = (name:string)=>name.trim()')).toEqual([]);
  expect(await lintFormattedSource('export const loadName = (name:any)=>name.trim()')).toContain(
    '@typescript-eslint/no-explicit-any',
  );
});
