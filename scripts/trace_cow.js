const fs = require('fs'); const { PNG } = require('pngjs'); const IT = require('imagetracerjs');
const [,, src, out] = process.argv;
const png = PNG.sync.read(fs.readFileSync(src));
const pal = [[50,45,42],[42,37,34],[36,35,31],[26,26,21],[247,247,247],[199,199,199],[237,130,138],[190,92,106]]
  .map(([r,g,b]) => ({r,g,b,a:255})).concat([{r:0,g:0,b:0,a:0}]);
const svg = IT.imagedataToSVG({width: png.width, height: png.height, data: png.data}, {
  colorsampling: 0, pal, colorquantcycles: 1, ltres: 2.2, qtres: 2.2, pathomit: 40,
  blurradius: 0, strokewidth: 4, linefilter: true, roundcoords: 1, viewbox: true, rightangleenhance: false });
fs.writeFileSync(out, svg); console.log('svg bytes', svg.length);
