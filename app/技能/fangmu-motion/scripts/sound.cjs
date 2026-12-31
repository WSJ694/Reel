'use strict';

// 只写纯音效。at 用成片时间轴的秒数，db 调整原小样的相对音量。
// 例：mix('effects.wav', 4, [{at: 0.24, kind: 'press'}, {at: 2, kind: 'air', db: -2}])
const fs = require('node:fs');
const path = require('node:path');
const RATE = 48000, BPF = 6, CHUNK = 8192;
const kinds = new Set(['press', 'clip', 'drop', 'stamp', 'swipe', 'paper', 'air', 'pen']);
const peakLimit = Math.floor(0x800000 * 10 ** (-2.02 / 20));

function header(frames) {
  const bytes = frames * BPF;
  const b = Buffer.alloc(44);
  b.write('RIFF', 0);
  b.writeUInt32LE(36 + bytes, 4);
  b.write('WAVEfmt ', 8);
  b.writeUInt32LE(16, 16);
  b.writeUInt16LE(1, 20); // PCM
  b.writeUInt16LE(2, 22);
  b.writeUInt32LE(RATE, 24);
  b.writeUInt32LE(RATE * BPF, 28);
  b.writeUInt16LE(BPF, 32);
  b.writeUInt16LE(24, 34);
  b.write('data', 36);
  b.writeUInt32LE(bytes, 40);
  return b;
}

// 随包小样均为标准 44 字节头的 PCM24 双声道 WAV。重新测峰，允许替换同规格音效。
function load(kind) {
  const b = fs.readFileSync(path.join(__dirname, '..', 'assets', 'sfx', kind + '.wav'));
  const frames = (b.length - 44) / BPF;
  if (!Number.isInteger(frames) || frames < 1 || !b.subarray(0, 44).equals(header(frames))) {
    throw new Error('音效文件格式异常：' + kind + '.wav');
  }
  const samples = new Int32Array(frames * 2);
  let peak = 0, center = 0;
  for (let i = 0; i < samples.length; i++) {
    samples[i] = b.readIntLE(44 + i * 3, 3);
    if (Math.abs(samples[i]) > peak) {
      peak = Math.abs(samples[i]);
      center = Math.floor(i / 2);
    }
  }
  return {samples, frames, center};
}

function writeAll(fd, b) {
  let pos = 0;
  while (pos < b.length) {
    const n = fs.writeSync(fd, b, pos, b.length - pos);
    if (!n) throw new Error('写入音轨中断');
    pos += n;
  }
}

function mix(outputWavPath, durationSeconds, events) {
  if (!Number.isFinite(durationSeconds) || durationSeconds <= 0) throw new RangeError('音轨时长无效');
  const total = Math.round(durationSeconds * RATE);
  if (total < 1 || total * BPF + 36 > 0xffffffff) throw new RangeError('音轨超出 WAV 时长范围，请分段处理');
  if (!Array.isArray(events)) throw new TypeError('events 应为音效数组');
  const bank = new Map();
  const queue = events.map((e, i) => {
    if (!e || !kinds.has(e.kind)) throw new TypeError('未知音效，序号 ' + (i + 1));
    const {at, kind, db = 0} = e;
    if (!Number.isFinite(at) || at < 0 || at >= durationSeconds) throw new RangeError('音效时间超出片长，序号 ' + (i + 1));
    if (!Number.isFinite(db) || db > 24) throw new RangeError('音效增益须为有限数值且不超过 +24 dB，序号 ' + (i + 1));
    if (!bank.has(kind)) bank.set(kind, load(kind));
    const sound = bank.get(kind);
    // 首帧前没有预留时间时保留自然起音。其余动作按各自波峰对齐。
    const start = Math.max(0, Math.min(total - 1, Math.round(at * RATE)) - sound.center);
    return {at, kind, db, start, end: start + sound.frames, samples: sound.samples};
  }).sort((a, b) => a.at - b.at);

  for (let i = 0; i < queue.length; i++) {
    const e = queue[i];
    const gap = Math.min(i ? e.at - queue[i - 1].at : Infinity,
      i + 1 < queue.length ? queue[i + 1].at - e.at : Infinity);
    let gain = e.db;
    if (gap < .46) gain -= e.kind === 'press' || e.kind === 'stamp' ? .37 : 1.26;
    else if (gap < .8) gain -= .48;
    if (e.kind === 'pen' && gap < .18) gain -= 2.45;
    if (e.kind === 'stamp') gain -= .72;
    if (e.kind === 'air') gain -= .67;
    e.scale = 10 ** (gain / 20);
  }
  queue.sort((a, b) => a.start - b.start);

  const fd = fs.openSync(outputWavPath, 'wx');
  try {
    writeAll(fd, header(total));
    const data = new Float64Array(CHUNK * 2), pcm = Buffer.alloc(CHUNK * BPF);
    let next = 0, active = [];
    for (let pos = 0; pos < total; pos += CHUNK) {
      const stop = Math.min(total, pos + CHUNK);
      active = active.filter(e => e.end > pos);
      while (next < queue.length && queue[next].start < stop) active.push(queue[next++]);
      pcm.fill(0);
      if (active.length) {
        data.fill(0);
        for (const e of active) {
          const lo = Math.max(pos, e.start), hi = Math.min(stop, e.end);
          for (let j = lo; j < hi; j++) {
            const target = (j - pos) * 2, src = (j - e.start) * 2;
            data[target] += e.samples[src] * e.scale;
            data[target + 1] += e.samples[src + 1] * e.scale;
          }
        }
        for (let j = pos; j < stop; j++) {
          const i = (j - pos) * 2;
          const peak = Math.max(1, Math.abs(data[i]), Math.abs(data[i + 1]));
          const gain = Math.min(1, peakLimit / peak) * Math.min(1, (total - j - 1) / 96);
          pcm.writeIntLE(Math.round(data[i] * gain), i * 3, 3);
          pcm.writeIntLE(Math.round(data[i + 1] * gain), i * 3 + 3, 3);
        }
      }
      writeAll(fd, pcm.subarray(0, (stop - pos) * BPF));
    }
  } finally {
    fs.closeSync(fd);
  }
}
module.exports = {mix};
