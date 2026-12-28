# t1. [TypeScript checks](t1-typescript-checks.test.ts)

## t1.1 using Prettier and ESLint together

### t1.1.1 ESLint accepts formatted TypeScript and rejects explicit any

**Feature** — Contributors should be able to format TypeScript without introducing lint errors. Formatting must still leave unsafe code detectable.

**Test** — Apply the repository’s Prettier and ESLint settings to the same function with a string parameter and with an explicit any. Only the second version should trigger the explicit-any rule.
