const assert = require('node:assert/strict');
const packageJson = require('../package.json');

assert.equal(packageJson.name, 'odeuius');
assert.equal(packageJson.private, true);
assert.equal(typeof packageJson.scripts.start, 'string');
console.log('javascript smoke test: ok');
