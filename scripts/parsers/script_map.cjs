'use strict';
const {parse} = require('./vendor/babel-parser.cjs');
const fs = require('node:fs');
const types = {
  ClassDeclaration:'class', ClassExpression:'class', TSInterfaceDeclaration:'interface',
  TSEnumDeclaration:'enum', TSTypeAliasDeclaration:'type', TSModuleDeclaration:'namespace',
  FunctionDeclaration:'function', FunctionExpression:'function', ArrowFunctionExpression:'function',
  TSDeclareFunction:'function', ClassMethod:'method', ObjectMethod:'method',
  ClassPrivateMethod:'method', TSMethodSignature:'method', TSDeclareMethod:'method',
  TSCallSignatureDeclaration:'method', TSConstructSignatureDeclaration:'constructor'
};

function label(node) {
  if (!node) return '';
  if (node.type === 'PrivateName') return '#' + node.id.name;
  if (node.type === 'MemberExpression') return [label(node.object),label(node.property)].filter(Boolean).join('.');
  return node.name || (node.type === 'StringLiteral' ? node.value : '');
}

function visit(node, scope, assigned, source, rows) {
  if (!node || typeof node.type !== 'string') return;
  const kind = types[node.type];
  let name = label(node.id) || label(node.key) || assigned;
  if (kind) {
    name ||= '<anonymous@' + node.loc.start.column + '>';
    if (node.kind === 'get' || node.kind === 'set') name = node.kind + ' ' + name;
    if (node.static) name = 'static ' + name;
    const params = node.params || node.parameters;
    if (params) {
      const args = [];
      for (const p of params) {
        const arg = p.left || p.parameter || p;
        const type = arg.typeAnnotation?.typeAnnotation;
        args.push(type ? source.slice(type.start,type.end) : label(arg) || '_');
      }
      name += '(' + args.join(', ') + ')';
    }
    scope = scope.concat(name);
    rows.push([node.loc.start.line, node.kind === 'constructor' ? 'constructor' : kind, scope.join('.')]);
  }
  for (const [key, child] of Object.entries(node)) {
    if (!child || typeof child !== 'object' || key === 'loc' || key.endsWith('Comments')) continue;
    let binding = '';
    if (key === 'init' || key === 'value') binding = label(node.id) || label(node.key);
    if (key === 'right') binding = label(node.left);
    if (node.type === 'ExportDefaultDeclaration') binding = 'default';
    const owner = binding && child.type === 'ObjectExpression' ? scope.concat(binding) : scope;
    if (Array.isArray(child)) {
      for (const item of child) visit(item,owner,'',source,rows);
    } else visit(child,owner,binding,source,rows);
  }
}

const result = Object.create(null);
for (const [file,source] of Object.entries(JSON.parse(fs.readFileSync(0,'utf8')))) {
  const plugins = ['decorators-legacy'];
  if (/\.[cm]?tsx?$/i.test(file)) plugins.push(['typescript',{dts:/\.d\.ts$/i.test(file)}]);
  if (/\.(?:[cm]?jsx?|tsx)$/i.test(file)) plugins.push('jsx');
  let ast;
  try {
    ast = parse(source,{sourceType:'unambiguous',plugins});
  } catch (error) {
    if (error.code !== 'BABEL_PARSER_SYNTAX_ERROR') throw error;
    result[file] = null;
    continue;
  }
  result[file] = [];
  visit(ast.program,[], '',source,result[file]);
}
process.stdout.write(JSON.stringify(result));
