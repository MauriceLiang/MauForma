<!-- Adapted MIT-licensed implementation; notice in resources/references/scroll-patterns-mit-license.txt. Read the scene guide first; examples are illustrative, not mandatory defaults. -->

# The looping video hero

Use this pattern for an authorized ambient film behind a hero. Anchor the copy to a quiet part of the frame. A wide contained film can use the same pattern. For a film the visitor drives, see [scroll film](film.md).

## Markup

```html
<section class="hero">
  <video id="hero-film" class="hero__film" muted loop playsinline preload="none" poster="/media/hero-poster.webp" aria-hidden="true">
    <source src="/media/hero.webm" type="video/webm" />
    <source src="/media/hero.mp4" type="video/mp4" />
  </video>
  <div class="hero__copy">
    <p class="hero__note rise" style="--d: 0.1s">Two commissions open this winter</p>
    <h1 class="hero__title rise" style="--d: 0.2s">Technology crafted for all.<br />Not <em class="serif">machines</em>.</h1>
    <p class="hero__sub rise" style="--d: 0.35s">…</p>
    <div class="hero__cta rise" style="--d: 0.5s"><a class="btn" href="#contact">Book a call</a></div>
    <button class="hero__playback" type="button" aria-controls="hero-film" hidden>Play background video</button>
  </div>
</section>
```

## The film fades in once it can play

Use the poster as the initial surface. Reveal the film when playback actually starts. Keep a playback control available while looping is enabled.

```css
.hero { position: relative; min-height: 100svh; overflow: clip; background: var(--ground) url('/media/hero-poster.webp') center / cover no-repeat; }
.hero__film { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; opacity: 0; transition: opacity 0.9s cubic-bezier(0.16, 1, 0.3, 1); }
.hero__film.is-ready { opacity: 1; }
.hero__copy { position: relative; z-index: 1; }
```

```js
const film = document.querySelector('.hero__film');
const button = document.querySelector('.hero__playback');
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
const update = () => {
  button.hidden = reduced.matches;
  button.textContent = film.paused ? 'Play background video' : 'Pause background video';
  film.classList.toggle('is-ready', !reduced.matches && !film.paused);
};
const play = () => film.play().catch(update);
button.addEventListener('click', () => film.paused ? play() : film.pause());
film.addEventListener('playing', update);
film.addEventListener('pause', update);
reduced.addEventListener('change', () => {
  if (reduced.matches) film.pause();
  update();
});
update();
if (!reduced.matches) play();
```

In a component, remove the listeners and pause playback on unmount. Preserve the poster on a blocked autoplay or unavailable video.

## The entrance

One keyframe, staggered by a delay per block. No animation library.

```css
@keyframes rise {
  from { opacity: 0; transform: translate3d(0, 18px, 0); }
  to { opacity: 1; transform: none; }
}
.rise { animation: rise 0.8s cubic-bezier(0.16, 1, 0.3, 1) both; animation-delay: var(--d, 0s); }
@media (prefers-reduced-motion: reduce) {
  .rise { animation: none; }
  .hero__film { transition: none; }
}
```

## Encode the loop

```bash
# H.264, no audio, fast start, 1080p
ffmpeg -i in.mp4 -an -vf "scale=1920:-2" -c:v libx264 -preset slow -crf 24 -pix_fmt yuv420p -movflags +faststart public/media/hero.mp4
# VP9 WebM, usually smaller
ffmpeg -i in.mp4 -an -vf "scale=1920:-2" -c:v libvpx-vp9 -b:v 0 -crf 34 -row-mt 1 public/media/hero.webm
# Poster from the first frame
ffmpeg -i public/media/hero.mp4 -frames:v 1 -c:v libwebp -quality 80 public/media/hero-poster.webp
```

Keep a hero loop under about 6 MB. If the first and last frames don't match, cut the loop where they
do, or play the clip forward then reversed and encode that.

## Readability over the film

Choose or generate a film with a calm area where the copy sits for the whole loop, and anchor the
copy there. Move the film (`object-position`) before you dim it. If text still fights the picture, use
a soft text shadow (`0 2px 18px rgb(0 0 0 / 0.4)`) or a gradient only under the copy, never a flat
dark wash over the whole film.
