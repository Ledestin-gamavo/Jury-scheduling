// Exécute le moteur d'analyse de la plateforme (visualiseur.html) sans navigateur.
//
// Usage : node scripts/visualizer_engine.cjs <visualiseur.html> <instance_v3.json> <solution_v3.json>
// Sortie : JSON {structural_instance, structural_solution, valid, errors, metrics}.
//
// Le script de la page est exécuté dans un contexte isolé où le DOM est
// remplacé par un objet neutre ; seules les fonctions pures de validation
// (structuralInstance, structuralSolution, analyze) sont appelées.
'use strict';
const fs = require('fs');
const vm = require('vm');

const [page, instanceFile, solutionFile] = process.argv.slice(2);
if (!page || !instanceFile || !solutionFile) {
  console.error('usage: node visualizer_engine.cjs <page.html> <instance.json> <solution.json>');
  process.exit(2);
}
const html = fs.readFileSync(page, 'utf8');
const start = html.indexOf('>', html.indexOf('<script')) + 1;
const code = html.slice(start, html.lastIndexOf('</script>'));

// Objet neutre : toute propriété ou tout appel renvoie le même objet.
const stub = new Proxy(function () {}, {
  get: (target, prop) => (prop === Symbol.toPrimitive ? () => '' : stub),
  apply: () => stub,
  set: () => true,
});
const context = vm.createContext({
  document: stub, window: stub, navigator: stub, localStorage: stub,
  structuredClone, console, setTimeout, clearTimeout, Map, Set, JSON, Math, Number, Error,
});
vm.runInContext(
  code + '\n;globalThis.__api={structuralInstance,structuralSolution,analyze,'
       + 'setInstance:(x)=>{state.instance=x;}};',
  context, { timeout: 10000 },
);
const api = context.__api;
const instance = JSON.parse(fs.readFileSync(instanceFile, 'utf8'));
const solution = JSON.parse(fs.readFileSync(solutionFile, 'utf8'));
const out = { structural_instance: api.structuralInstance(instance) };
api.setInstance(instance); // structuralSolution compare instance_id à l'instance chargée
out.structural_solution = api.structuralSolution(solution);
if (!out.structural_instance.length && !out.structural_solution.length) {
  const a = api.analyze(instance, solution);
  out.valid = a.valid;
  out.errors = a.errors;
  out.metrics = a.metrics;
}
process.stdout.write(JSON.stringify(out));
