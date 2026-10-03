<!-- The site's name with its logo: an ammonite, a fossil sea creature with a coiled shell crossed by
     ridges ("ribs"). The logo is a closed, coiled shell (the coil) with short lines across its outer
     turns (the ribs), and an outer edge that bulges between the ribs. -->
<script setup>
import { APP_NAME } from "../lib/config.js";

// ---- How the logo is drawn ----
// It's drawn on a 24 x 24 grid (see viewBox below), so it stays sharp at any size.
//
// THE COIL is made of half-circles that get bigger each time, alternating between going over the top
// and under the bottom, all starting and ending on the same horizontal line (y = MIDDLE_Y):
//
//   1st half-circle: radius 1.4, over the top, going right
//   2nd half-circle: radius 2.8, underneath,   going left
//   3rd half-circle: radius 4.2, over the top, going right   ... 5 in total.
//
// Each half-circle is 2 x its radius wide, so it ends that far from where it started. The radius grows
// by RADIUS_STEP each time, which sets the gap between neighbouring turns (wide enough to fit the ribs).
//
// THE OPENING: a real ammonite is a closed, roughly round shell, not a spiral with a loose tail.
// So the coil ends with a short straight line from its last point back to the turn just inside it.
//
// THE RIBS are short straight lines across the two outermost turns, one every RIB_EVERY_DEGREES degrees,
// each pointing at the centre of its half-circle and reaching from the turn inside it to the turn itself.
// (Ribs on the inner turns too made the middle look like a sunburst, so they stop there.)
//
// THE BULGES: on the two outermost turns, the edge puffs outwards between each pair of ribs, giving the
// shell a segmented, scalloped outline. So instead of one smooth half-circle, those turns are drawn as
// one small outward curve per gap between ribs.
//
// All of it becomes SVG "paths": a line of drawing instructions for the browser:
//   "M x y"             move the pen to (x, y) without drawing
//   "L x y"             draw a straight line to (x, y)
//   "A r r 0 0 1 x y"   draw a circle-shaped curve of radius r to (x, y)
//                       ("0 0 1" = not rotated, the short way round, clockwise)
//   "Q cx cy x y"       draw a smooth curve to (x, y) that bends towards the "pull point" (cx, cy)
//
// The same drawing, with the numbers written out, is in public/favicon.svg (the browser-tab icon).
// If you change anything here, update that file to match.

const START_X = 10.6; // where the coil starts; chosen so the whole logo sits in the middle of the grid
const MIDDLE_Y = 12.6;
const RADIUS_STEP = 1.4;
const HALF_CIRCLES = 5;
// Degrees between neighbouring ribs, going round each half-circle from 0 to 180 (its two ends, which
// get no rib). Every 20 degrees = 8 ribs per half-circle: dense enough to look like a ribbed shell.
const RIB_EVERY_DEGREES = 20;
// How far outwards (in grid units) each bulge's curve is pulled. Bigger = puffier bulges.
const BULGE_PULL = 1.1;

// The two outermost half-circles (numbers 4 and 5) get the ribs and the bulges.
const OUTER_HALF_CIRCLES = [HALF_CIRCLES - 1, HALF_CIRCLES];

/** Round to 2 decimals, so the drawing instructions stay short. */
function round(value) {
  return Math.round(value * 100) / 100;
}

// Odd-numbered half-circles go right, over the top; even-numbered ones go left, underneath.
function isOverTheTop(n) {
  return n % 2 === 1;
}

/** Where each half-circle's centre is (x), and where it ends (x). Index = half-circle number 1, 2, 3, ... */
function measureHalfCircles() {
  const centers = [];
  const endXs = [];
  let x = START_X;
  for (let n = 1; n <= HALF_CIRCLES; n++) {
    const radius = n * RADIUS_STEP;
    const endX = isOverTheTop(n) ? x + 2 * radius : x - 2 * radius;
    centers[n] = (x + endX) / 2;
    endXs[n] = endX;
    x = endX;
  }
  return { centers, endXs };
}

const { centers, endXs } = measureHalfCircles();

/**
 * The point (as "x y" text) at a given distance from half-circle n's centre, at a given angle.
 * Angles go from 0 (the right-hand end) to 180 (the left-hand end), the way a protractor does.
 */
function pointOnHalfCircle(n, distance, degrees) {
  const angle = (degrees * Math.PI) / 180; // JavaScript's sin/cos use radians, not degrees
  // In SVG, y grows DOWNWARDS, so "over the top" means a smaller y.
  const upOrDown = isOverTheTop(n) ? -1 : 1;
  const x = centers[n] + distance * Math.cos(angle);
  const y = MIDDLE_Y + upOrDown * distance * Math.sin(angle);
  return `${round(x)} ${round(y)}`;
}

/** The angles where ribs go, plus both ends: [0, 20, 40, ..., 180]. */
function ribAnglesWithEnds() {
  const angles = [];
  for (let degrees = 0; degrees <= 180; degrees += RIB_EVERY_DEGREES) angles.push(degrees);
  return angles;
}

/** Drawing instructions for one outer half-circle as a row of bulges, one between each pair of ribs. */
function bulgingHalfCircle(n) {
  const radius = n * RADIUS_STEP;
  // Over the top, the pen travels from the left end (180) to the right end (0); underneath, the other way.
  const angles = isOverTheTop(n) ? ribAnglesWithEnds().reverse() : ribAnglesWithEnds();
  let path = "";
  for (let i = 1; i < angles.length; i++) {
    const halfway = (angles[i - 1] + angles[i]) / 2;
    // Curve to the next rib, pulled outwards at the halfway angle: that's what makes the bulge.
    path += ` Q ${pointOnHalfCircle(n, radius + BULGE_PULL, halfway)} ${pointOnHalfCircle(n, radius, angles[i])}`;
  }
  return path;
}

/** The coil's drawing instructions: smooth inner turns, bulging outer turns, then the closed opening. */
function buildCoil() {
  let path = `M ${START_X} ${MIDDLE_Y}`;
  for (let n = 1; n <= HALF_CIRCLES; n++) {
    if (OUTER_HALF_CIRCLES.includes(n)) {
      path += bulgingHalfCircle(n);
    } else {
      const radius = round(n * RADIUS_STEP);
      path += ` A ${radius} ${radius} 0 0 1 ${round(endXs[n])} ${MIDDLE_Y}`;
    }
  }
  // Close the shell's opening: a straight line back to the turn just inside, on the same side.
  // That turn starts where half-circle number HALF_CIRCLES - 2 ends.
  path += ` L ${round(endXs[HALF_CIRCLES - 2])} ${MIDDLE_Y}`;
  return path;
}

/** The ribs' drawing instructions: one short line per rib, across the two outer turns. */
function buildRibs() {
  let path = "";
  for (const n of OUTER_HALF_CIRCLES) {
    const innerRadius = (n - 2) * RADIUS_STEP; // the turn inside it, on the same side
    const outerRadius = n * RADIUS_STEP;
    for (let degrees = RIB_EVERY_DEGREES; degrees < 180; degrees += RIB_EVERY_DEGREES) {
      path += ` M ${pointOnHalfCircle(n, innerRadius, degrees)} L ${pointOnHalfCircle(n, outerRadius, degrees)}`;
    }
  }
  return path.trim();
}

const COIL_PATH = buildCoil();
const RIBS_PATH = buildRibs();
</script>

<template>
  <div class="brand">
    <!-- aria-hidden: the logo is decoration; screen readers read the site name next to it instead. -->
    <svg class="brand__mark" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round"
      stroke-linejoin="round" aria-hidden="true">
      <path :d="COIL_PATH" stroke-width="1.5" />
      <path :d="RIBS_PATH" stroke-width="0.8" />
    </svg>
    <div>
      <p class="brand__name">{{ APP_NAME }}</p>
      <p class="brand__tagline">Ask the collections in plain English</p>
    </div>
  </div>
</template>
