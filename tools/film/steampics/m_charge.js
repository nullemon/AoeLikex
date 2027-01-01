// Moving picture 1: the clash. The scene of the first screenshot (elephants.js) in motion and nearer: the elephants come on, the line of spears breaks round them. At the end eight pictures melt into the beginning.
const scene = require('./elephants.js').lay.toString();
module.exports = { battle: 'seleucus', colours: [0, 1], loop: 4.4, fold: 0.4, fps: 20, before: 0.7, lay: { toString: () => `(async (K) => { await (${scene})(K); K.noPrints(); K.camera([[-4, 3.4, 0.5, -0.3], [9, 3.4, 0.5, -0.3]]); return K.count(); })` } };
