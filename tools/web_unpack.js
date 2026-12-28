// Restore the exact Kaiju archive before WASM opens it. Reuse one scratch
// buffer, bounded by the largest single stream, for all in-place writes.
function unpackGeometry(bytes, recipe) {
    const started = performance.now();
    const data = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
    let scratch = new Uint8Array(0);
    function stage(base, length) {
        if (length > scratch.length) scratch = new Uint8Array(length);
        scratch.set(bytes.subarray(base, base + length));
    }
    function word(i, n) {
        return scratch[i] | (scratch[i+n] << 8) | (scratch[i+2*n] << 16) | (scratch[i+3*n] << 24);
    }
    for (const [base, n] of recipe.indices) {
        stage(base, n*4);
        let index = 0;
        for (let i = 0; i < n; ++i) {
            index = (index + word(i, n)) >>> 0;
            data.setUint32(base + i*4, index, true);
        }
    }
    // Byte copies via DataView work even when archive entries are unaligned.
    function copy(dst, src, size) {
        for (let i = 0; i < size; i += 4)
            data.setUint32(dst+i, data.getUint32(src+i, true), true);
    }
    for (const [position, normal, uv, color, count, pages] of recipe.vertices) {
        for (let p = 0; p < pages.length; p += 2) {
            const base = pages[p], n = pages[p+1];
            stage(base, n*64);
            let literal = n*4;
            bytes.fill(0, base, base+n*64);
            for (let i = 0; i < n; ++i) {
                const dst = base + i*64;
                const ref = word(i, n) >>> 0;
                if (ref === 0) {
                    bytes.set(scratch.subarray(literal, literal+64), dst);
                    literal += 64;
                    continue;
                }
                if (ref > count) throw new Error("Invalid geometry reference. Refresh the page.");
                const v = ref-1;
                copy(dst, position+v*12, 12);
                copy(dst+12, normal+v*12, 12);
                copy(dst+40, uv+v*8, 8);
                copy(dst+48, color+v*16, 16);
            }
        }
    }
    performance.measure("unpack geometry", {start: started});
}

