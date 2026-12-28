import type { ViteUserConfig } from 'vitest/config';

import { loadCoverageFiles } from '@zyplux/cz/coverage-files';

export default {
  test: {
    coverage: {
      enabled: true,
      include: await loadCoverageFiles(import.meta.dirname),
      provider: 'istanbul',
      thresholds: {
        branches: 90,
        functions: 90,
        lines: 90,
        statements: 90,
      },
    },
  },
} satisfies ViteUserConfig;
