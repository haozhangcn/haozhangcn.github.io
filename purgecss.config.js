module.exports = {
  content: ["_site/**/*.html", "_site/**/*.js"],
  css: ["_site/assets/css/*.css"],
  output: "_site/assets/css/",
  skippedContentGlobs: ["_site/assets/**/*.html"],
  safelist: {
    standard: ["js-reveal", "is-visible", "is-active", "is-loaded", "transition", "table-dark"],
    deep: [/view-transition/],
  },
};
