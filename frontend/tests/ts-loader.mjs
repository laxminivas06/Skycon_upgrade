import { registerHooks } from 'node:module';
import { readFileSync, existsSync, statSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';
import ts from 'typescript';

const TS_EXTENSIONS = ['.ts', '.tsx', '.mts', '.cts'];

function resolveExtensionless(specifier, parentURL) {
  if (!specifier.startsWith('.') && !specifier.startsWith('/')) {
    return null;
  }
  const parentDir = parentURL ? path.dirname(fileURLToPath(parentURL)) : process.cwd();
  const basePath = specifier.startsWith('/') ? specifier : path.resolve(parentDir, specifier);

  const candidates = [basePath];
  for (const ext of TS_EXTENSIONS) {
    candidates.push(basePath + ext);
  }
  for (const ext of TS_EXTENSIONS) {
    candidates.push(path.join(basePath, `index${ext}`));
  }

  for (const candidate of candidates) {
    if (existsSync(candidate) && statSync(candidate).isFile()) {
      return candidate;
    }
  }
  return null;
}

registerHooks({
  resolve(specifier, context, nextResolve) {
    if (specifier.endsWith('.css')) {
      return {
        shortCircuit: true,
        url: 'data:text/javascript,export default {};',
      };
    }
    const resolved = resolveExtensionless(specifier, context.parentURL);
    if (resolved) {
      return {
        shortCircuit: true,
        url: pathToFileURL(resolved).href,
      };
    }
    return nextResolve(specifier, context);
  },

  load(url, context, nextLoad) {
    if (!url.startsWith('file://')) {
      return nextLoad(url, context);
    }
    const filePath = fileURLToPath(url);
    const isTs = TS_EXTENSIONS.some((ext) => filePath.endsWith(ext));
    if (!isTs) {
      return nextLoad(url, context);
    }
    const sourceText = readFileSync(filePath, 'utf8');
    const transpiled = ts.transpileModule(sourceText, {
      fileName: filePath,
      compilerOptions: {
        module: ts.ModuleKind.ESNext,
        target: ts.ScriptTarget.ES2022,
        jsx: ts.JsxEmit.ReactJSX,
        esModuleInterop: true,
        sourceMap: false,
      },
    });
    return {
      shortCircuit: true,
      format: 'module',
      source: transpiled.outputText,
    };
  },
});
