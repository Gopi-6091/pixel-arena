import { useEffect, useRef } from "react";

// Draw in low resolution so the skyline, water and trees share a pixel grid.
function paint(canvas) {
  const w = (canvas.width = Math.max(240, Math.round(innerWidth / 3))),
    h = (canvas.height = Math.round(innerHeight / 3));
  const c = canvas.getContext("2d");
  let seed = 42;
  function random() {
    seed = (seed * 16807) % 2147483647;
    return seed / 2147483647;
  }
  function box(x, y, width, height, color) {
    c.fillStyle = color;
    c.fillRect(
      Math.floor(x),
      Math.floor(y),
      Math.ceil(width),
      Math.ceil(height),
    );
  }
  const shore = Math.round(h * 0.76),
    sunX = w * 0.28;
  function gradient(top, bottom, colors) {
    const g = c.createLinearGradient(0, top, 0, bottom);
    colors.forEach((color, i) =>
      g.addColorStop(i / (colors.length - 1), color),
    );
    return g;
  }
  box(
    0,
    0,
    w,
    h,
    gradient(0, shore, ["#0c0929", "#211051", "#512182", "#b93898", "#ff817d"]),
  );
  for (let i = 0; i < w * 0.9; i++) {
    const x = random() * w,
      y = random() * shore;
    box(x, y, 1, 1, random() < 0.45 ? "#ffffffad" : "#ce88ff77");
    if (i % 23 === 0) {
      box(x - 1, y, 3, 1, "#ffdeff");
      box(x, y - 1, 1, 3, "#ffdeff");
    }
  }
  for (let i = 0; i < 26; i++) {
    const x = random() * w,
      y = h * (0.32 + random() * 0.36);
    for (let j = 0; j < 12; j++)
      box(x + random() * 45, y - random() * 5, random() * 22, 2, "#ed69cc18");
  }
  const r = Math.min(w * 0.083, h * 0.13);
  for (let i = 0; i < 2 * r; i++) {
    const dx = Math.sqrt(r * r - (i - r) ** 2);
    if (i < r || i % 5 > 0)
      box(
        sunX - dx,
        h * 0.705 - 2 * r + i,
        dx * 2,
        1,
        gradient(h * 0.705 - 2 * r, h * 0.705, ["#ffec95", "#ff6586"]),
      );
  }
  for (const [layer, color] of ["#8d368f", "#54217b", "#30175e"].entries()) {
    let y = 0;
    for (let x = 0; x < w; x++) {
      y = y * 0.91 + random() * 3 - 1.5;
      const high =
        h *
          (0.08 +
            0.04 * Math.sin(x / 18 + layer * 3) +
            0.05 * Math.cos(x / 36 + layer) -
            layer * 0.014) +
        y;
      box(x, shore - high, 1, Math.max(1, high + 1), color);
    }
  }
  for (let x = 0; x < w;) {
    const width = 3 + Math.floor(random() * 9),
      height = 4 + Math.floor(random() ** 2 * h * 0.13);
    box(x, shore - height, width, height, "#1b1046");
    if (height > 20) box(x + 2, shore - height - 5, 1, 5, "#211044");
    for (let i = 1; i < width - 1; i += 3)
      for (let j = 2; j < height; j += 3)
        if (random() < 0.42)
          box(x + i, shore - j, 1, 1, random() < 0.5 ? "#ff70ba" : "#8765ff");
    x += width + 1;
  }
  box(
    0,
    shore,
    w,
    h - shore,
    gradient(shore, h, ["#ae429e", "#4d2178", "#140d39"]),
  );
  for (let i = 0; i < w * 2; i++) {
    const x = random() * w,
      y = shore + random() * (h - shore);
    box(
      x,
      y,
      random() * 12,
      1,
      Math.abs(x - sunX) < random() * r ? "#ff9a9577" : "#19094b55",
    );
  }
  for (let side of [0, 1])
    for (let i = 0; i < w * 0.29; i += 2) {
      const x = side ? w - i : i,
        base = h * (0.81 + (i / w) * 0.7) + random() * 4;
      box(x, base, 3, h, "#0b0822");
      const height = random() ** 3 * h * 0.32 * Math.max(0, 1 - i / (w * 0.24));
      for (let j = 0; j < height; j++) {
        const span = Math.floor(j * 0.19 * (0.65 + (j % 6) / 12));
        box(x - span, base - height + j, span * 2 + 1, 2, "#0b0822");
      }
    }
}
export function Scene() {
  const ref = useRef(null);
  useEffect(() => {
    const draw = () => paint(ref.current);
    draw();
    window.addEventListener("resize", draw);
    return () => window.removeEventListener("resize", draw);
  }, []);
  return <canvas aria-hidden="true" ref={ref} />;
}
export function Alien() {
  return (
    <svg
      aria-hidden="true"
      viewBox="0 0 11 8"
      width="34"
      fill="currentColor"
      shapeRendering="crispEdges"
    >
      <path
        fillRule="evenodd"
        d="M2 0h1v1H2zm6 0h1v1H8zM3 1h1v1H3zm4 0h1v1H7zM2 2h7v1h1v1h1v3h-1V5H9v2H8V6H3v1H2V5H1v2H0V4h1V3h1zm1 2v1h1V4zm4 0v1h1V4zM3 7h2v1H3zm3 0h2v1H6z"
      />
    </svg>
  );
}
