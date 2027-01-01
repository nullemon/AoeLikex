// 1a. ELEPHANTS: the same stage as 1_charge.js, another moment and place of the camera.
const C = require('./1_charge.js'); module.exports = { ...C, seconds: 1.6, lay: { toString: () => C.lay.toString().replace("PART = 'c'", "PART = 'a'") } };
