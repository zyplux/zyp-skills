import { ESLint } from 'eslint';
import { format } from 'prettier';
import { test as base } from 'vitest';

import lintConfig from '#eslint-config';
import formatConfig from '#prettier-config';

export const test = base.extend('lintFormattedSource', () => {
  const eslint = new ESLint({ overrideConfig: lintConfig, overrideConfigFile: true });
  return async (source: string) => {
    const filePath = 'eslint.config.ts';
    const formatted = await format(source, { ...formatConfig, filepath: filePath });
    const [report] = await eslint.lintText(formatted, { filePath });
    return report?.messages.map(message => message.ruleId);
  };
});
export { expect } from 'vitest';
