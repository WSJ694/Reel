// Reel • 让指针、键盘、跨分支移动和详情使用同一个用途表。
const ReelDrop=(()=>{
 const route={"Koda 灵感|p63-dark-card-wall":["1-2","2-2","3-0"],"Koda 灵感|p64-hud-loop-ring":["1-2","2-2","3-0"],"Koda 灵感|p65-glyph-blueprint":["1-2","4-0","2-2"],"Koda 灵感|b07-icon-caption":["1-2","4-0","2-2"],"Koda 灵感|g01-ink-scroll-title":["1-2","2-2","3-0"],"Koda 灵感|g02-double-exposure-portrait":["1-2","2-2","3-0"],"Koda 灵感|f13-pixel-hud-lyric-mv":["1-2","2-2","3-0"],"Koda 灵感|p67-savings-logo-orbit":["1-2","2-2","3-0"],"Koda 灵感|p66-data-morph-sketch":["1-2","2-2","3-0"],"Koda 灵感|p04-syllable-slam":["1-2","4-0","2-2"],"Koda 灵感|b01-headline-card":["1-2","2-2","3-0"],"Koda 灵感|p09-mascot-dot-wordmark":["1-2","2-2","3-0"],"Koda 灵感|g03-geometric-collage-poster":["1-2","2-2","3-0"],"Koda 灵感|p68-vectorize-recolor":["1-2","2-2","3-0"],"Koda 灵感|p75-every-source-ruler":["1-2","2-2","3-0"],"Koda 灵感|p59-glass-fan-spectrogram":["1-2","4-0","2-2"],"Koda 灵感|b03-keyword-pill":["1-2","2-2","3-0"],"Koda 灵感|p12-disc-wipe-mark":["1-2","2-1","2-2","3-0"],"Koda 灵感|g04-photo-corridor":["1-2","2-2","3-0"],"Koda 灵感|p69-phone-clockface":["1-2","3-1","2-2","3-0"],"Koda 灵感|g06-riso-data-chart":["1-2","2-2","3-0"],"Koda 灵感|z10-verb-swap-headline":["1-2","4-0","2-2"],"Koda 灵感|b04-big-stat":["1-2","2-2","3-0"],"Koda 灵感|t02-word-cut-credentials":["1-2","2-2","3-0"],"Koda 灵感|g05-halftone-portrait-title":["1-2","2-2","3-0"],"Koda 灵感|p70-pixel-review-run":["1-2","2-2","3-0"],"Koda 灵感|g07-gallery-timeline":["1-2","2-2","3-0"],"Koda 灵感|z33-lyric-spring":["1-2","4-0","2-2"],"Koda 灵感|b05-step-checklist":["1-2","2-2","3-0"],"Koda 灵感|p16-endless-ideas-wordmark":["1-2","2-2","3-0"],"Koda 灵感|p06-same-face-stack":["1-2","2-2","3-0"],"Koda 灵感|p71-release-panels":["1-2","2-2","3-0"],"Koda 灵感|g08-paper-line-walkthrough":["1-2","2-2","3-0"],"Koda 灵感|z34-echo-stack":["1-2","4-0","2-2"],"Koda 灵感|b58-word-pic":["1-2","2-2","3-0"],"Koda 灵感|p18-pixel-wipe-wordmark":["1-2","2-2","3-0"],"Koda 灵感|p14-question-photo-reveal":["1-2","2-2","3-0"],"Koda 灵感|p72-tilted-agent-panel":["1-2","2-2","3-0"],"Koda 灵感|t04-pixel-number":["1-2","2-2","3-0"],"Koda 灵感|z35-specimen-title":["1-2","4-0","2-2"],"Koda 灵感|b08-chapter-badge":["1-2","2-2","3-0"],"Koda 灵感|p19-glow-button-mark":["1-2","2-2","3-0"],"Koda 灵感|p17-flip-stack-orbit":["1-2","2-2","3-0"],"Koda 灵感|p73-launcher-macro-tour":["1-2","2-2","3-0"],"Koda 灵感|p33-health-widgets-line":["1-2","2-2","3-0"],"Koda 灵感|z36-type-specimen":["1-2","4-0","2-2"],"Koda 灵感|b06-lesson-quote":["1-2","2-2","3-0"],"Koda 灵感|p22-brand-field-endcard":["1-2","2-2","3-0"],"Koda 灵感|p24-ring-burst-lockup":["1-2","2-2","3-0"],"Koda 灵感|p74-task-belt-pile":["1-2","2-2","3-0"],"Koda 灵感|p41-auto-order-route-map":["1-2","2-2","3-0"],"Koda 灵感|z59-pixel-control-collage":["1-2","4-0","2-2"],"Koda 灵感|b09-follow-card-click":["1-2","2-2","3-0"],"Koda 灵感|p23-glow-wordmark-endcard":["1-2","2-2","3-0"],"Koda 灵感|t20-prompt-reknit-jacket":["1-2","2-2","3-0"],"Koda 灵感|p76-play-morph-burst":["1-2","2-2","3-0"],"Koda 灵感|z20-stat-bars-count":["1-2","2-2","3-0"],"Koda 灵感|z62-merch-lockup-montage":["1-2","4-0","2-2"],"Koda 灵感|b93-behind-headline":["1-2","2-2","3-0"],"Koda 灵感|p25-mark-construct-lockup":["1-2","2-2","3-0"],"Koda 灵感|t30-build-steps-dot-portrait":["1-2","2-2","3-0"],"Koda 灵感|p77-motion-curve-unlock":["1-2","2-2","3-0"],"Koda 灵感|z21-orbit-timer":["1-2","2-2","3-0"],"Koda 灵感|z69-pixel-claim-zoom":["1-2","4-0","2-2"],"Koda 灵感|b23-profile-card-pop":["1-2","2-2","3-0"],"Koda 灵感|p26-photo-orbit-lockup":["1-2","2-2","3-0"],"Koda 灵感|z73-same-stack-swap":["1-2","2-2","3-0"],"Koda 灵感|p78-prompt-cam-follow":["1-2","2-2","3-0"],"Koda 灵感|z22-billion-roll":["1-2","2-2","3-0"],"Koda 灵感|z75-specimen-glitch-hud":["1-2","4-0","2-2"],"Koda 灵感|b88-face-spotlight":["1-2","2-2","3-0"],"Koda 灵感|p27-hire-button-endcard":["1-2","2-2","3-0"],"Koda 灵感|z74-angle-moodboard-cuts":["1-2","2-2","3-0"],"Koda 灵感|p01-macro-edit-pullback":["1-2","2-2","3-0"],"Koda 灵感|z23-counter-burst-title":["1-2","2-2","3-0"],"Koda 灵感|z76-palette-type-spec":["1-2","4-0","2-2"],"Koda 灵感|b68-circle-callout":["1-2","2-2","3-0"],"Koda 灵感|p28-radial-mark-lockup":["1-2","2-2","3-0"],"Koda 灵感|p49-grid-frame-fill":["1-2","2-2","3-0"],"Koda 灵感|p02-prompt-push-in":["1-2","2-2","3-0"],"Koda 灵感|z24-platform-grid":["1-2","2-2","3-0"],"Koda 灵感|z80-genre-roll-hybrid-title":["1-2","4-0","2-2"],"Koda 灵感|b02-overhead-question":["1-2","2-2","3-0"],"Koda 灵感|p29-orb-dock-lockup":["1-2","2-2","3-0"],"Koda 灵感|p03-glass-button-handoff":["1-2","2-2","3-0"],"Koda 灵感|z49-invoice-loss-roll":["1-2","2-2","3-0"],"Koda 灵感|z81-punch-through-word":["1-2","4-0","2-2"],"Koda 灵感|b10-gradient-italic-keyword":["1-2","2-2","3-0"],"Koda 灵感|p31-block-wordmark-guides":["1-2","2-2","3-0"],"Koda 灵感|p05-agent-flip-carousel":["1-2","2-2","3-0"],"Koda 灵感|z50-idle-cost-cards":["1-2","2-2","3-0"],"Koda 灵感|z83-ink-bloom-prompt-cards":["1-2","4-0","2-2"],"Koda 灵感|b35-top-chart":["1-2","2-2","3-0"],"Koda 灵感|p44-wordmark-ring-sphere":["1-2","2-2","3-0"],"Koda 灵感|p07-sealed-chip-board":["1-2","2-2","3-0"],"Koda 灵感|z51-count-peel-upload":["1-2","2-2","3-0"],"Koda 灵感|z84-lens-word-pullback":["1-2","4-0","2-2"],"Koda 灵感|b44-step-pill":["1-2","2-2","3-0"],"Koda 灵感|z26-pulse-lockup-cta":["1-2","2-2","3-0"],"Koda 灵感|p08-ink-fuse-square":["1-2","2-2","3-0"],"Koda 灵感|z77-scatter-to-one-place":["1-2","4-0","2-2"],"Koda 灵感|b59-split-panel":["1-2","2-2","3-0"],"Koda 灵感|z28-signoff-lockup":["1-2","2-2","3-0"],"Koda 灵感|p10-agent-keeps-working":["1-2","2-2","3-0"],"Koda 灵感|b82-chapter-rail":["1-2","2-2","3-0"],"Koda 灵感|z29-word-build-logo":["1-2","2-2","3-0"],"Koda 灵感|p11-evidence-recast":["1-2","2-2","3-0"],"Koda 灵感|b53-paper-quote":["1-2","2-2","3-0"],"Koda 灵感|z30-tile-logo-lockup":["1-2","2-2","3-0"],"Koda 灵感|t01-checklist-pullback":["1-2","2-2","3-0"],"Koda 灵感|b89-comment-keyword":["1-2","2-2","3-0"],"Koda 灵感|z52-claim-to-mark":["1-2","2-2","3-0"],"Koda 灵感|t03-one-click-cascade":["1-2","2-2","3-0"],"Koda 灵感|b94-thumb-wall":["1-2","2-2","3-0"],"Koda 灵感|z53-question-orbit-intro":["1-2","2-2","3-0"],"Koda 灵感|p13-agent-tab-meet":["1-2","2-2","3-0"],"Koda 灵感|b24-source-tag":["1-2","2-2","3-0"],"Koda 灵感|z54-dot-to-system":["1-2","2-2","3-0"],"Koda 灵感|p15-pixel-headline-card":["1-2","2-2","3-0"],"Koda 灵感|b69-sticker-cutout":["1-2","2-2","3-0"],"Koda 灵感|z55-meet-pullback-lockup":["1-2","2-2","3-0"],"Koda 灵感|p20-voice-pill-lockup":["1-2","2-2","3-0"],"Koda 灵感|b11-chest-stack":["1-2","2-2","3-0"],"Koda 灵感|z56-name-flip-handoff":["1-2","2-2","3-0"],"Koda 灵感|p21-click-imagine-site":["1-2","2-2","3-0"],"Koda 灵感|b26-side-phrase-pop":["1-2","2-2","3-0"],"Koda 灵感|z57-five-to-wordmark":["1-2","2-2","3-0"],"Koda 灵感|p32-avatar-glance-lockup":["1-2","2-2","3-0"],"Koda 灵感|b36-proof-card":["1-2","2-2","3-0"],"Koda 灵感|z58-bracket-name-roll":["1-2","2-2","3-0"],"Koda 灵感|p34-orb-learns-payoff":["1-2","2-2","3-0"],"Koda 灵感|b45-chest-point":["1-2","2-2","3-0"],"Koda 灵感|z61-meet-name-lockup":["1-2","2-2","3-0"],"Koda 灵感|p35-folder-orbit-sort":["1-2","2-2","3-0"],"Koda 灵感|b60-phone-float":["1-2","3-1","2-2","3-0"],"Koda 灵感|z63-bars-blur-to-name":["1-2","2-2","3-0"],"Koda 灵感|p36-check-wave-connected":["1-2","2-2","3-0"],"Koda 灵感|b83-icon-node-track":["1-2","2-2","3-0"],"Koda 灵感|z64-focus-dissolve-cta":["1-2","2-1","2-2","3-0"],"Koda 灵感|p37-device-tilt-reveal":["1-2","2-2","3-0"],"Koda 灵感|b54-highlight-doc":["1-2","2-2","3-0"],"Koda 灵感|z67-orbit-intro-number-roll":["1-2","4-0","2-2"],"Koda 灵感|p38-mood-orbs-pause":["1-2","2-2","3-0"],"Koda 灵感|b90-button-upgrade":["1-2","2-2","3-0"],"Koda 灵感|z68-pile-up-to-wordmark":["1-2","2-2","3-0"],"Koda 灵感|p40-four-ways-cards":["1-2","2-2","3-0"],"Koda 灵感|b95-notes-board":["1-2","2-2","3-0"],"Koda 灵感|z70-glitch-logo-wave-line":["1-2","2-2","3-0"],"Koda 灵感|p42-orb-network-agent-card":["1-2","2-2","3-0"],"Koda 灵感|b25-logo-stack":["1-2","2-2","3-0"],"Koda 灵感|z82-made-in-tweet-flash":["1-2","2-2","3-0"],"Koda 灵感|p43-core-toggle-forward":["1-2","2-2","3-0"],"Koda 灵感|b70-verdict-pop":["1-2","2-2","3-0"],"Koda 灵感|p30-gallery-brand-punch":["1-2","2-2","3-0"],"Koda 灵感|p45-toggle-slider-stack":["1-2","2-2","3-0"],"Koda 灵感|b12-chest-card":["1-2","2-2","3-0"],"Koda 灵感|p46-type-return-rewind":["1-2","4-0","2-2"],"Koda 灵感|b27-extruded-word":["1-2","2-2","3-0"],"Koda 灵感|p47-agent-alert-dock":["1-2","2-2","3-0"],"Koda 灵感|b37-ledger":["1-2","2-2","3-0"],"Koda 灵感|p48-hub-agent-burst":["1-2","2-2","3-0"],"Koda 灵感|b46-ranked-rail":["1-2","2-2","3-0"],"Koda 灵感|p50-pixel-swap-montage":["1-2","2-1","2-2","3-0"],"Koda 灵感|b61-side-shot":["1-2","2-2","3-0"],"Koda 灵感|p51-surface-columns":["1-2","2-2","3-0"],"Koda 灵感|b84-countdown-hourglass":["1-2","2-2","3-0"],"Koda 灵感|p52-every-screen-desk":["1-2","3-1","2-2","3-0"],"Koda 灵感|b55-type-line":["1-2","4-0","2-2"],"Koda 灵感|p53-integrations-launch-arrow":["1-2","2-2","3-0"],"Koda 灵感|b91-circle-follow":["1-2","2-2","3-0"],"Koda 灵感|p54-corner-card-grid":["1-2","2-2","3-0"],"Koda 灵感|b96-paper-cutout":["1-2","2-2","3-0"],"Koda 灵感|p55-glyph-grid-laptop":["1-2","2-2","3-0"],"Koda 灵感|b71-word-stickers":["1-2","2-2","3-0"],"Koda 灵感|p56-source-montage-select":["1-2","2-2","3-0"],"Koda 灵感|b13-search-title":["1-2","2-2","3-0"],"Koda 灵感|p60-orb-persona-cycle":["1-2","2-2","3-0"],"Koda 灵感|b28-keyword-block":["1-2","2-2","3-0"],"Koda 灵感|p61-ink-persona-replies":["1-2","2-2","3-0"],"Koda 灵感|b38-calc-lines":["1-2","2-2","3-0"],"Koda 灵感|p62-component-reel-frame":["1-2","2-2","3-0"],"Koda 灵感|b47-serif-index":["1-2","2-2","3-0"],"Koda 灵感|t13-cards-to-chat-connectors":["1-2","2-2","3-0"],"Koda 灵感|b62-corner-sticker":["1-2","2-2","3-0"],"Koda 灵感|t14-prompt-voice-cards":["1-2","2-2","3-0"],"Koda 灵感|b85-elapsed-timer":["1-2","2-2","3-0"],"Koda 灵感|t15-pick-back-generate":["1-2","2-2","3-0"],"Koda 灵感|b56-caption-hang-card":["1-2","4-0","2-2"],"Koda 灵感|t16-team-cursors-dashboard":["1-2","2-2","3-0"],"Koda 灵感|b92-link-in-bio":["1-2","2-2","3-0"],"Koda 灵感|t17-logo-dive-prompt":["1-2","4-0","2-2"],"Koda 灵感|b72-impact-word":["1-2","2-2","3-0"],"Koda 灵感|t18-agent-asks-format":["1-2","2-2","3-0"],"Koda 灵感|b14-number-hook":["1-2","2-2","3-0"],"Koda 灵感|t19-agent-log-flag":["1-2","2-2","3-0"],"Koda 灵感|b29-glow-sign":["1-2","2-2","3-0"],"Koda 灵感|t21-keystroke-answer":["1-2","2-2","3-0"],"Koda 灵感|b39-spec-flip":["1-2","2-2","3-0"],"Koda 灵感|t22-voice-route-agents":["1-2","2-2","3-0"],"Koda 灵感|b48-list-window":["1-2","2-2","3-0"],"Koda 灵感|t23-phone-approve-inbox":["1-2","3-1","2-2","3-0"],"Koda 灵感|b63-framed-talk":["1-2","2-2","3-0"],"Koda 灵感|t26-bot-scans-posts":["1-2","2-2","3-0"],"Koda 灵感|b86-chapter-card":["1-2","2-2","3-0"],"Koda 灵感|t27-request-to-brief-approve":["1-2","2-2","3-0"],"Koda 灵感|b57-excerpt-card":["1-2","2-2","3-0"],"Koda 灵感|t28-shortlist-outreach":["1-2","2-2","3-0"],"Koda 灵感|b73-comment-scatter":["1-2","2-2","3-0"],"Koda 灵感|t29-pick-drag-generate":["1-2","2-2","3-0"],"Koda 灵感|b15-word-card-open":["1-2","2-2","3-0"],"Koda 灵感|t31-logo-click-agent-plan":["1-2","2-2","3-0"],"Koda 灵感|b30-image-cut-keyword":["1-2","2-2","3-0"],"Koda 灵感|t32-refund-chat-number-picker":["1-2","2-2","3-0"],"Koda 灵感|b40-price-burst":["1-2","2-2","3-0"],"Koda 灵感|t33-prompt-code-wheel":["1-2","2-2","3-0"],"Koda 灵感|b49-rule-card":["1-2","2-2","3-0"],"Koda 灵感|z11-device-to-integrations":["1-2","3-1","2-2","3-0"],"Koda 灵感|b64-flank-pair":["1-2","2-2","3-0"],"Koda 灵感|z12-agents-to-engine":["1-2","2-2","3-0"],"Koda 灵感|b87-number-slam":["1-2","2-1","2-2","3-0"],"Koda 灵感|z13-replace-your-stack":["1-2","2-2","3-0"],"Koda 灵感|b74-click-keys":["1-2","2-2","3-0"],"Koda 灵感|z14-inline-card-headline":["1-2","2-2","3-0"],"Koda 灵感|b16-comment-reply-open":["1-2","2-2","3-0"],"Koda 灵感|z15-sentence-to-prompt":["1-2","4-0","2-2"],"Koda 灵感|b31-burst-tag":["1-2","2-2","3-0"],"Koda 灵感|z16-caret-chase-prompt":["1-2","2-2","3-0"],"Koda 灵感|b41-spec-callout":["1-2","2-2","3-0"],"Koda 灵感|z17-chat-accent-prompt":["1-2","2-2","3-0"],"Koda 灵感|b50-flow-nodes":["1-2","2-2","3-0"],"Koda 灵感|z18-step-ink-list":["1-2","2-2","3-0"],"Koda 灵感|b65-compare-board":["1-2","2-2","3-0"],"Koda 灵感|z19-form-pills-language-roll":["1-2","2-2","3-0"],"Koda 灵感|b75-role-arrow":["1-2","2-2","3-0"],"Koda 灵感|z25-price-to-url":["1-2","2-2","3-0"],"Koda 灵感|b17-magazine-cover-title":["1-2","2-2","3-0"],"Koda 灵感|z27-drop-your-url":["1-2","2-2","3-0"],"Koda 灵感|b32-command-bubble":["1-2","2-2","3-0"],"Koda 灵感|z40-prompt-send-click":["1-2","2-2","3-0"],"Koda 灵感|b42-route-map":["1-2","2-2","3-0"],"Koda 灵感|z42-prompt-shrink-line":["1-2","2-2","3-0"],"Koda 灵感|b51-icon-row-focus":["1-2","2-2","3-0"],"Koda 灵感|z44-cards-to-dots-tagline":["1-2","2-2","3-0"],"Koda 灵感|b66-mention-chip":["1-2","2-2","3-0"],"Koda 灵感|z45-own-ours-both":["1-2","2-2","3-0"],"Koda 灵感|b76-aside-note":["1-2","2-2","3-0"],"Koda 灵感|z46-detail-tile-whip":["1-2","2-2","3-0"],"Koda 灵感|b18-torn-paper-title":["1-2","4-0","2-2"],"Koda 灵感|z47-orbit-badges-platform":["1-2","2-2","3-0"],"Koda 灵感|b33-margin-note":["1-2","4-0","2-2"],"Koda 灵感|z48-prompt-connect-services":["1-2","2-2","3-0"],"Koda 灵感|b43-desk-counter":["1-2","2-2","3-0"],"Koda 灵感|z65-intro-to-create-button":["1-2","2-2","3-0"],"Koda 灵感|b52-tier-board":["1-2","2-2","3-0"],"Koda 灵感|z66-prism-word-assemble":["1-2","2-2","3-0"],"Koda 灵感|b67-duo-split":["1-2","2-2","3-0"],"Koda 灵感|t11-broll-drop-headline":["1-2","2-2","3-0"],"Koda 灵感|b77-head-emote":["1-2","2-2","3-0"],"Koda 灵感|t12-prompt-send-agent":["1-2","2-2","3-0"],"Koda 灵感|b19-floating-collage-title":["1-2","2-2","3-0"],"Koda 灵感|t24-box-describe-generate":["1-2","2-2","3-0"],"Koda 灵感|b34-thought-words":["1-2","2-2","3-0"],"Koda 灵感|t25-prompt-cover-burst":["1-2","2-2","3-0"],"Koda 灵感|b78-sticky-notes":["1-2","2-2","3-0"],"Koda 灵感|z31-handle-tagline-card":["1-2","2-2","3-0"],"Koda 灵感|b20-slant-title-bar":["1-2","2-2","3-0"],"Koda 灵感|z32-brace-pixel-intro":["1-2","2-2","3-0"],"Koda 灵感|b79-polaroid-stack":["1-2","2-2","3-0"],"Koda 灵感|z41-prompt-attach-send":["1-2","2-2","3-0"],"Koda 灵感|b21-question-rain":["1-2","2-2","3-0"],"Koda 灵感|z43-claim-to-surface":["1-2","2-2","3-0"],"Koda 灵感|b80-pixel-dialog":["1-2","2-2","3-0"],"Koda 灵感|z60-question-montage":["1-2","2-2","3-0"],"Koda 灵感|b22-glyph-swap-title":["1-2","2-2","3-0"],"Koda 灵感|p58-conveyor-pick-genre":["1-2","2-2","3-0"],"Koda 灵感|b81-doodle-frame":["1-2","2-2","3-0"],"Koda 灵感|k01-course-header":["1-2","2-2","3-0"],"Koda 灵感|k02-rank-split":["1-2","2-2","3-0"],"Koda 灵感|k03-equation-hook":["1-2","2-2","3-0"],"Koda 灵感|k06-typed-hook":["1-2","4-0","2-2"],"Koda 灵感|z01-era-swap-words":["1-2","2-2","3-0"],"Koda 灵感|z02-pain-stack":["1-2","2-2","3-0"],"Koda 灵感|z03-ink-crumble":["1-2","2-2","3-0"],"Koda 灵感|z05-stutter-echo-cta":["1-2","2-2","3-0"],"Koda 灵感|z06-word-rise-caption":["1-2","4-0","2-2"],"Koda 灵感|z07-capsule-cursor-question":["1-2","4-0","2-2"],"Koda 灵感|z08-poster-chapter-title":["1-2","2-2","3-0"],"Koda 灵感|z09-payoff-bloom":["1-2","2-2","3-0"],"Koda 灵感|z37-busywork-icon-row":["1-2","2-2","3-0"],"Koda 灵感|z38-manual-to-autopilot":["1-2","2-2","3-0"],"Koda 灵感|z39-fleet-whip-lineup":["1-2","2-2","3-0"],"Koda 灵感|z04-invoice-twist":["1-2","2-2","3-0"],"Koda 灵感|s02-anime-awakening":["1-2","3-0"],"Koda 灵感|s04-red-thread-launch":["1-2","3-0"],"Koda 灵感|s01-perspective-illusion":["1-2","3-0"],"Koda 灵感|ae-data-streams":["1-2","2-2","3-0"],"Koda 灵感|ae-training-posters":["1-2","3-0"],"Koda 灵感|ae-city-cuts":["1-2","3-0"],"Koda 灵感|ae-holo-stickers":["1-2","3-0"],"Koda 灵感|ae-icon-line":["1-2","3-0"],"Koda 灵感|ae-frosted-folder":["1-2","3-0"],"Koda 灵感|light-count":["1-2","3-0"],"Koda 灵感|ae-finance-rise":["1-2","3-0"],"Koda 灵感|ae-rolling-list":["1-2","3-0"],"Koda 灵感|ae-macro-keywords":["1-2","3-0"],"Koda 灵感|print-focus":["1-2","2-2","3-0"],"Koda 灵感|mixed-lines":["1-2","3-0"],"Koda 灵感|ae-torn-title":["1-2","3-0"],"Koda 灵感|ae-dust-type":["1-2","3-0"],"Koda 灵感|spring-words":["1-2","4-0"],"Koda 灵感|brush-names":["1-2","3-0"],"Koda 灵感|ae-lyric-burst":["1-2","3-0"],"Koda 灵感|ae-letter-echo":["1-2","3-0"],"Koda 灵感|s07-map-route-3d":["1-2","3-1","3-0"],"Koda 灵感|ae-type-shake":["1-2","3-0"],"Koda 灵感|s03-3d-story-mv":["1-2","3-1","3-0"],"Koda 灵感|ae-paper-unfold":["1-2","3-0"],"Koda 灵感|ae-radio-collage":["1-2","3-0"],"Koda 灵感|ae-ocean-beams":["1-2","3-0"],"Koda 灵感|ae-polar-star":["1-2","3-0"],"Koda 灵感|brand-flash":["1-2","2-2","3-0"],"Koda 灵感|ae-voxel-orbit":["1-2","2-2","3-0"],"Koda 灵感|ae-portrait-deck":["1-2","3-0"],"Koda 灵感|ae-paper-stock":["1-2","3-0"],"Koda 灵感|ae-arched-folio":["1-2","3-0"],"Koda 灵感|ae-halo-opener":["1-2","3-0"],"Koda 灵感|glass-texture":["1-2","3-0"],"Koda 灵感|kinetic-highlight":["1-2","3-0"],"Koda 灵感|ae-prism-facets":["1-2","3-0"],"Koda 灵感|ae-liquid-chrome":["1-2","3-0"],"Koda 灵感|ae-headline-cuts":["1-2","2-2","3-0"],"Koda 灵感|ae-ripple-glass":["1-2","3-0"],"Koda 灵感|signal-glow":["1-2","3-0"],"Koda 灵感|ae-chroma-wheel":["1-2","3-0"],"Koda 灵感|neon-folio":["1-2","3-0"],"Koda 灵感|pop-folder":["1-2","3-0"],"Koda 灵感|ae-glass-input":["1-2","3-0"],"Koda 灵感|ae-focus-trace":["1-2","3-0"],"Koda 灵感|paper-flicker":["1-2","3-0"],"Koda 灵感|motion-transitions":["1-2","2-1","3-0"],"Koda 灵感|ae-vertical-launch":["1-2","3-0"],"Koda 灵感|ae-search-focus":["1-2","3-0"],"Koda 灵感|ae-result-card":["1-2","3-0"],"Koda 灵感|ae-mark-cycle":["1-2","3-0"],"Koda 灵感|ae-molten-type":["1-2","3-0"],"Koda 灵感|s05-watercolor-lyric-mv":["1-2","3-0"],"Koda 灵感|ae-candy-type":["1-2","3-0"],"Koda 灵感|s06-cel-anime-3d":["1-2","3-1","3-0"],"Koda 灵感|ae-floating-wall":["1-2","3-0"],"Koda 灵感|ae-spectral-poster":["1-2","3-0"],"Koda 灵感|ae-film-wrap":["1-2","3-0"],"Koda 灵感|ae-solar-halo":["1-2","3-0"],"Koda 灵感|ae-magnet-array":["1-2","3-0"],"Koda 灵感|ae-ink-wipe":["1-2","3-0"],"Koda 灵感|ae-pencil-press":["1-2","3-0"],"Koda 灵感|ae-film-gate":["1-2","3-0"],"Koda 灵感|ae-film-burn":["1-2","3-0"],"Koda 灵感|ae-flash-cut":["1-2","3-0"],"Koda 灵感|ae-digital-tear":["1-2","3-0"],"Koda 灵感|ae-crt-signals":["1-2","3-0"],"Koda 灵感|ae-source-scan":["1-2","3-0"],"Koda 灵感|ae-warning-tape":["1-2","3-0"],"Koda 灵感|ae-archive-cuts":["1-2","3-0"],"效果与转场|builtin.brightness@1":["1-2"],"效果与转场|builtin.saturate@1":["1-2"],"效果与转场|builtin.blur@1":["1-2"],"效果与转场|builtin.zoom@1":["1-2","3-0"],"效果与转场|builtin.invert@1":["1-2"],"效果与转场|builtin.tint@1":["1-2"],"效果与转场|builtin.tritone@1":["1-2"],"效果与转场|builtin.posterize@1":["1-2"],"效果与转场|builtin.threshold@1":["1-2"],"效果与转场|builtin.fill@1":["1-2"],"效果与转场|builtin.solid-composite@1":["1-2"],"效果与转场|builtin.shift-channels@1":["1-2"],"效果与转场|builtin.exposure@1":["1-2"],"效果与转场|builtin.levels@1":["1-2"],"效果与转场|builtin.color-balance-hls@1":["1-2"],"效果与转场|builtin.black-white@1":["1-2"],"效果与转场|builtin.channel-mixer@1":["1-2"],"效果与转场|builtin.brightness-contrast@1":["1-2"],"效果与转场|builtin.offset@1":["1-2","3-0"],"效果与转场|builtin.mirror@1":["1-2","3-0"],"效果与转场|builtin.twirl@1":["1-2","3-0"],"效果与转场|builtin.bulge@1":["1-2","3-0"],"效果与转场|builtin.polar@1":["1-2","3-0"],"效果与转场|builtin.spherize@1":["1-2","3-0"],"效果与转场|builtin.wave-warp@1":["1-2","3-0"],"效果与转场|builtin.motion-tile@1":["1-2","3-0"],"效果与转场|builtin.mosaic@1":["1-2","3-0"],"效果与转场|builtin.turbulent-displace@1":["1-2","3-0"],"效果与转场|builtin.directional-blur@1":["1-2"],"效果与转场|builtin.gaussian-blur@1":["1-2"],"效果与转场|builtin.box-blur@1":["1-2"],"效果与转场|builtin.sharpen@1":["1-2"],"效果与转场|builtin.find-edges@1":["1-2"],"效果与转场|builtin.ramp@1":["1-2"],"效果与转场|builtin.circle@1":["1-2"],"效果与转场|builtin.checkerboard@1":["1-2"],"效果与转场|builtin.grid@1":["1-2"],"效果与转场|builtin.linear-wipe@1":["1-2","2-1","3-0"],"效果与转场|builtin.radial-wipe@1":["1-2","2-1","3-0"],"效果与转场|builtin.venetian-blinds@1":["1-2","2-1","3-0"],"效果与转场|builtin.drop-shadow@1":["1-2","3-0"],"效果与转场|builtin.radial-blur@1":["1-2"],"效果与转场|builtin.channel-blur@1":["1-2"],"效果与转场|builtin.unsharp-mask@1":["1-2"],"效果与转场|builtin.glow@1":["1-2"],"效果与转场|builtin.bilateral-blur@1":["1-2"],"效果与转场|builtin.smart-blur@1":["1-2"],"效果与转场|builtin.minimax@1":["1-2"],"效果与转场|builtin.median@1":["1-2"],"效果与转场|builtin.dust-scratches@1":["1-2"],"效果与转场|builtin.emboss@1":["1-2"],"效果与转场|builtin.color-emboss@1":["1-2"],"效果与转场|builtin.transform@1":["1-2","3-0"],"效果与转场|builtin.corner-pin@1":["1-2","3-0"],"效果与转场|builtin.magnify@1":["1-2","3-0"],"效果与转场|builtin.optics-compensation@1":["1-2","3-0"],"效果与转场|builtin.ripple@1":["1-2","3-0"],"效果与转场|builtin.four-color-gradient@1":["1-2"],"效果与转场|builtin.ellipse@1":["1-2"],"效果与转场|builtin.beam@1":["1-2","3-0"],"效果与转场|builtin.strobe@1":["1-2","3-0"],"效果与转场|builtin.noise@1":["1-2","3-0"],"效果与转场|builtin.noise-alpha@1":["1-2","3-0"],"效果与转场|builtin.noise-hls@1":["1-2","3-0"],"效果与转场|builtin.noise-hls-auto@1":["1-2","3-0"],"效果与转场|builtin.scatter@1":["1-2","3-0"],"效果与转场|builtin.fractal-noise@1":["1-2","3-0"],"效果与转场|builtin.turbulent-noise@1":["1-2","3-0"],"效果与转场|builtin.cc-cross-blur@1":["1-2"],"效果与转场|builtin.cc-radial-blur@1":["1-2"],"效果与转场|builtin.cc-radial-fast-blur@1":["1-2"],"效果与转场|builtin.cc-vector-blur@1":["1-2"],"效果与转场|builtin.camera-lens-blur@1":["1-2"],"效果与转场|builtin.eyedropper-fill@1":["1-2"],"效果与转场|builtin.paint-bucket@1":["1-2"],"效果与转场|builtin.fractal@1":["1-2"],"效果与转场|builtin.brush-strokes@1":["1-2"],"效果与转场|builtin.cartoon@1":["1-2"],"效果与转场|builtin.contour-paint@1":["1-2"],"效果与转场|builtin.bezier-warp@1":["1-2","3-0"],"效果与转场|builtin.curl-noise@1":["1-2"],"效果与转场|builtin.cc-block-load@1":["1-2","2-1","3-0"],"效果与转场|builtin.cc-threshold@1":["1-2"],"效果与转场|builtin.median-legacy@1":["1-2"],"效果与转场|builtin.gaussian-blur-legacy@1":["1-2"],"效果与转场|builtin.cc-glass@1":["1-2"],"效果与转场|builtin.cc-plastic@1":["1-2"],"效果与转场|builtin.cc-mr-smoothie@1":["1-2"],"效果与转场|builtin.roughen-edges@1":["1-2"],"效果与转场|builtin.audio-spectrum@1":["1-2"],"效果与转场|builtin.audio-waveform@1":["1-2"],"效果与转场|builtin.audio-pulse@1":["1-2"],"效果与转场|builtin.stereo-mixer@1":["1-2","4-2"],"效果与转场|builtin.high-low-pass@1":["1-2","4-2"],"效果与转场|builtin.bass-treble@1":["1-2","4-2"],"效果与转场|builtin.parametric-eq@1":["1-2","4-2"],"效果与转场|builtin.audio-reverse@1":["1-2","4-2"],"效果与转场|builtin.audio-tone@1":["1-2","4-2"],"效果与转场|builtin.audio-modulator@1":["1-2","4-2"],"效果与转场|builtin.audio-delay@1":["1-2","4-2"],"效果与转场|builtin.audio-flanger@1":["1-2","4-2"],"效果与转场|builtin.audio-reverb@1":["1-2","4-2"],"效果与转场|builtin.audio-gate@1":["1-2","4-2"],"效果与转场|builtin.audio-compressor@1":["1-2","4-2"],"效果与转场|builtin.audio-deesser@1":["1-2","4-2"],"效果与转场|builtin.audio-distortion@1":["1-2","4-2"],"效果与转场|builtin.camera-shake-deblur@1":["1-2"],"效果与转场|builtin.posterize-time@1":["1-2","3-0"],"效果与转场|builtin.time-difference@1":["1-2","3-0"],"效果与转场|builtin.echo@1":["1-2","3-0"],"效果与转场|builtin.wide-time@1":["1-2","3-0"],"效果与转场|builtin.force-motion-blur@1":["1-2","3-0"],"效果与转场|builtin.time-displacement@1":["1-2","3-0"],"效果与转场|builtin.timewarp@1":["1-2","3-0"],"效果与转场|builtin.pixel-motion-blur@1":["1-2","3-0"],"效果与转场|builtin.color-stabilizer@1":["1-2","3-0"],"效果与转场|builtin.cc-wire-frame-offset@1":["1-2","3-0"],"效果与转场|builtin.rolling-shutter@1":["1-2","3-0"],"效果与转场|builtin.analysis-mask@1":["1-2","3-0"],"效果与转场|builtin.analysis-depth@1":["1-2","3-0"],"效果与转场|builtin.analysis-track@1":["1-2","3-0"],"效果与转场|builtin.photo-filter@1":["1-2"],"效果与转场|builtin.vibrance@1":["1-2"],"效果与转场|builtin.hue-saturation@1":["1-2"],"效果与转场|builtin.color-balance@1":["1-2"],"效果与转场|builtin.arithmetic@1":["1-2"],"效果与转场|builtin.gamma-pedestal-gain@1":["1-2"],"效果与转场|builtin.cc-color-offset@1":["1-2"],"效果与转场|builtin.cc-toner@1":["1-2"],"效果与转场|builtin.channel-combiner@1":["1-2"],"效果与转场|builtin.levels-individual@1":["1-2"],"效果与转场|builtin.selective-color@1":["1-2"],"效果与转场|builtin.extract@1":["1-2"],"效果与转场|builtin.color-key@1":["1-2"],"效果与转场|builtin.luma-key@1":["1-2"],"效果与转场|builtin.remove-color-matting@1":["1-2"],"效果与转场|builtin.linear-color-key@1":["1-2"],"效果与转场|builtin.leave-color@1":["1-2"],"效果与转场|builtin.change-color@1":["1-2"],"效果与转场|builtin.change-to-color@1":["1-2"],"效果与转场|builtin.cc-kernel@1":["1-2"],"效果与转场|builtin.unmult@1":["1-2"],"效果与转场|builtin.refine-hard-matte@1":["1-2"],"效果与转场|builtin.refine-soft-matte@1":["1-2"],"效果与转场|builtin.simple-choker@1":["1-2"],"效果与转场|builtin.matte-choker@1":["1-2"],"效果与转场|builtin.spill-suppressor@1":["1-2"],"效果与转场|builtin.auto-levels@1":["1-2"],"效果与转场|builtin.auto-contrast@1":["1-2"],"效果与转场|builtin.equalize@1":["1-2"],"效果与转场|builtin.cineon-converter@1":["1-2"],"效果与转场|builtin.hdr-compander@1":["1-2"],"效果与转场|builtin.cc-overbrights@1":["1-2"],"效果与转场|builtin.hdr-tonemap@1":["1-2"],"效果与转场|builtin.video-limiter@1":["1-2"],"效果与转场|builtin.broadcast-colors@1":["1-2"],"效果与转场|builtin.apply-color-lut@1":["1-2"],"效果与转场|builtin.arbitrary-map@1":["1-2"],"效果与转场|builtin.curves@1":["1-2"],"效果与转场|builtin.color-range@1":["1-2"],"效果与转场|builtin.cc-color-neutralizer@1":["1-2"],"效果与转场|builtin.color-difference-key@1":["1-2"],"效果与转场|builtin.auto-color@1":["1-2"],"效果与转场|builtin.colorama@1":["1-2"],"效果与转场|builtin.ocio-color-space@1":["1-2"],"效果与转场|builtin.ocio-display@1":["1-2"],"效果与转场|builtin.ocio-look@1":["1-2"],"效果与转场|builtin.ocio-cdl@1":["1-2"],"效果与转场|builtin.ocio-file@1":["1-2"],"效果与转场|builtin.add-grain@1":["1-2","3-0"],"效果与转场|builtin.remove-grain@1":["1-2","3-0"],"效果与转场|builtin.match-grain@1":["1-2","3-0"],"效果与转场|builtin.cc-wire-removal@1":["1-2"],"效果与转场|builtin.key-cleaner@1":["1-2"],"效果与转场|builtin.screen-key@1":["1-2"],"效果与转场|builtin.camera-tracker@1":["1-2","3-0"],"效果与转场|builtin.grow-bounds@1":["1-2"],"效果与转场|builtin.profile-convert@1":["1-2"],"效果与转场|builtin.lumetri-basic@1":["1-2"],"效果与转场|builtin.warp-stabilizer@1":["1-2","3-0"],"效果与转场|builtin.shadow-highlight@1":["1-2"],"效果与转场|builtin.inner-outer-key@1":["1-2"],"效果与转场|builtin.shadow-highlight-temporal@1":["1-2"],"效果与转场|builtin.auto-levels-temporal@1":["1-2"],"效果与转场|builtin.auto-contrast-temporal@1":["1-2"],"效果与转场|builtin.auto-color-temporal@1":["1-2"],"效果与转场|builtin.linear-hdr@1":["1-2"],"效果与转场|builtin.dissolve@1":["1-2","2-1","3-0"],"效果与转场|builtin.push@1":["1-2","2-1","3-0"],"效果与转场|builtin.wipe@1":["1-2","2-1","3-0"],"效果与转场|builtin.linear-dissolve@1":["1-2","2-1","3-0"],"效果与转场|builtin.control-slider@1":["1-2"],"效果与转场|builtin.control-angle@1":["1-2"],"效果与转场|builtin.control-point@1":["1-2"],"效果与转场|builtin.control-point-3d@1":["1-2","3-1"],"效果与转场|builtin.control-color@1":["1-2"],"效果与转场|builtin.control-checkbox@1":["1-2"],"效果与转场|builtin.control-dropdown@1":["1-2"],"效果与转场|builtin.control-layer@1":["1-2"],"效果与转场|builtin.set-matte@1":["1-2"],"效果与转场|builtin.gradient-wipe@1":["1-2","2-1","3-0"],"效果与转场|builtin.displacement-map@1":["1-2"],"效果与转场|builtin.blend@1":["1-2"],"效果与转场|builtin.source-offset@1":["1-2"],"效果与转场|builtin.adjustment@1":["1-2"],"效果与转场|builtin.set-channels@1":["1-2"],"效果与转场|builtin.compound-arithmetic@1":["1-2"],"效果与转场|builtin.difference-matte@1":["1-2"],"效果与转场|builtin.calculations@1":["1-2"],"效果与转场|builtin.cc-composite@1":["1-2"],"效果与转场|builtin.color-link@1":["1-2"],"效果与转场|builtin.3d-glasses@1":["1-2","3-1","3-0"],"效果与转场|builtin.cc-threshold-rgb@1":["1-2"],"效果与转场|builtin.cc-vignette@1":["1-2"],"效果与转场|builtin.cc-lens@1":["1-2","3-0"],"效果与转场|builtin.cc-slant@1":["1-2","3-0"],"效果与转场|builtin.cc-tiler@1":["1-2","3-0"],"效果与转场|builtin.cc-bend-it@1":["1-2","3-0"],"效果与转场|builtin.cc-split@1":["1-2","3-0"],"效果与转场|builtin.cc-split-2@1":["1-2","3-0"],"效果与转场|builtin.cc-bender@1":["1-2","3-0"],"效果与转场|builtin.cc-power-pin@1":["1-2","3-0"],"效果与转场|builtin.cc-smear@1":["1-2","3-0"],"效果与转场|builtin.cc-flo-motion@1":["1-2","3-0"],"效果与转场|builtin.cc-griddler@1":["1-2","3-0"],"效果与转场|builtin.cc-hextile@1":["1-2","3-0"],"效果与转场|builtin.cc-kaleida@1":["1-2","3-0"],"效果与转场|builtin.cc-light-burst@1":["1-2","3-0"],"效果与转场|builtin.cc-light-sweep@1":["1-2","3-0"],"效果与转场|builtin.cc-light-rays@1":["1-2","3-0"],"效果与转场|builtin.compound-blur@1":["1-2"],"效果与转场|builtin.texturize@1":["1-2"],"效果与转场|builtin.warp@1":["1-2","3-0"],"效果与转场|builtin.cc-blobbylize@1":["1-2","3-0"],"效果与转场|builtin.cc-burn-film@1":["1-2"],"效果与转场|builtin.cc-threads@1":["1-2"],"效果与转场|builtin.cc-page-turn@1":["1-2","2-1","3-0"],"效果与转场|builtin.cc-ripple-pulse@1":["1-2","3-0"],"效果与转场|builtin.write-on@1":["1-2","4-0"],"效果与转场|builtin.radio-waves@1":["1-2"],"效果与转场|builtin.cc-glue-gun@1":["1-2"],"效果与转场|builtin.vegas@1":["1-2"],"效果与转场|builtin.cell-pattern@1":["1-2"],"效果与转场|builtin.lens-flare@1":["1-2","3-0"],"效果与转场|builtin.advanced-lightning@1":["1-2","3-0"],"效果与转场|builtin.stroke@1":["1-2"],"效果与转场|builtin.scribble@1":["1-2"],"效果与转场|builtin.legacy-spill-suppressor@1":["1-2"],"效果与转场|builtin.reduce-interlace-flicker@1":["1-2"],"效果与转场|builtin.basic-3d@1":["1-2","3-1","3-0"],"效果与转场|builtin.cc-repetile@1":["1-2"],"效果与转场|builtin.lightning@1":["1-2","3-0"],"效果与转场|builtin.mesh-warp@1":["1-2","3-0"],"效果与转场|builtin.liquify@1":["1-2","3-0"],"效果与转场|builtin.smear@1":["1-2","3-0"],"效果与转场|builtin.reshape@1":["1-2","3-0"],"效果与转场|builtin.upscale@1":["1-2"],"效果与转场|builtin.scale-wipe@1":["1-2","2-1","3-0"],"效果与转场|builtin.jaws@1":["1-2","2-1","3-0"],"效果与转场|builtin.radial-scale-wipe@1":["1-2","2-1","3-0"],"效果与转场|builtin.grid-wipe@1":["1-2","2-1","3-0"],"效果与转场|builtin.line-sweep@1":["1-2","2-1","3-0"],"效果与转场|builtin.light-wipe@1":["1-2","2-1","3-0"],"效果与转场|builtin.iris-wipe@1":["1-2","2-1","3-0"],"效果与转场|builtin.image-wipe@1":["1-2","2-1","3-0"],"效果与转场|builtin.twister@1":["1-2","2-1","3-0"],"效果与转场|builtin.block-dissolve@1":["1-2","2-1","3-0"],"效果与转场|builtin.jaws-transition@1":["1-2","2-1","3-0"],"效果与转场|builtin.radial-scale-wipe-transition@1":["1-2","2-1","3-0"],"效果与转场|builtin.grid-wipe-transition@1":["1-2","2-1","3-0"],"效果与转场|builtin.line-sweep-transition@1":["1-2","2-1","3-0"],"效果与转场|builtin.light-wipe-transition@1":["1-2","2-1","3-0"],"效果与转场|builtin.iris-wipe-transition@1":["1-2","2-1","3-0"],"效果与转场|builtin.image-wipe-transition@1":["1-2","2-1","3-0"],"效果与转场|builtin.twister-transition@1":["1-2","2-1","3-0"],"效果与转场|builtin.block-dissolve-transition@1":["1-2","2-1","3-0"],"效果与转场|builtin.glass-wipe-transition@1":["1-2","2-1","3-0"],"效果与转场|builtin.warpomatic-transition@1":["1-2","2-1","3-0"],"效果与转场|builtin.card-wipe-transition@1":["1-2","2-1","3-0"],"效果与转场|builtin.timecode@1":["1-2"],"效果与转场|builtin.numbers@1":["1-2"],"效果与转场|builtin.basic-text@1":["1-2"],"效果与转场|builtin.path-text@1":["1-2"],"效果与转场|builtin.star-burst@1":["1-2","3-0"],"效果与转场|builtin.scatterize@1":["1-2","3-0"],"效果与转场|builtin.ball-action@1":["1-2","3-0"],"效果与转场|builtin.bubbles@1":["1-2","3-0"],"效果与转场|builtin.drizzle@1":["1-2","3-0"],"效果与转场|builtin.hair@1":["1-2","3-0"],"效果与转场|builtin.rainfall@1":["1-2","3-0"],"效果与转场|builtin.snowfall@1":["1-2","3-0"],"效果与转场|builtin.pixel-polly@1":["1-2","3-0"],"效果与转场|builtin.particle-systems@1":["1-2","3-0"],"效果与转场|builtin.mr-mercury@1":["1-2","3-0"],"效果与转场|builtin.particle-playground@1":["1-2","3-0"],"效果与转场|builtin.foam@1":["1-2","3-0"],"效果与转场|builtin.vr-rotate-sphere@1":["1-2","3-1","3-0"],"效果与转场|builtin.vr-sharpen@1":["1-2","3-1","3-0"],"效果与转场|builtin.vr-denoise@1":["1-2","3-1","3-0"],"效果与转场|builtin.vr-blur@1":["1-2","3-1","3-0"],"效果与转场|builtin.vr-glow@1":["1-2","3-1","3-0"],"效果与转场|builtin.vr-chromatic-aberration@1":["1-2","3-1","3-0"],"效果与转场|builtin.vr-color-gradients@1":["1-2","3-1","3-0"],"效果与转场|builtin.vr-plane-to-sphere@1":["1-2","3-1","3-0"],"效果与转场|builtin.vr-sphere-to-plane@1":["1-2","3-1","3-0"],"效果与转场|builtin.vr-converter@1":["1-2","3-1","3-0"],"效果与转场|builtin.vr-fractal-noise@1":["1-2","3-1","3-0"],"效果与转场|builtin.vr-digital-glitch@1":["1-2","3-1","3-0"],"效果与转场|builtin.aux-channel-extract@1":["1-2"],"效果与转场|builtin.cryptomatte@1":["1-2"],"效果与转场|builtin.extractor@1":["1-2"],"效果与转场|builtin.id-matte@1":["1-2"],"效果与转场|builtin.identifier@1":["1-2"],"效果与转场|builtin.depth-field@1":["1-2"],"效果与转场|builtin.depth-matte@1":["1-2"],"效果与转场|builtin.fog-3d@1":["1-2","3-1","3-0"],"效果与转场|builtin.card-dance@1":["1-2","3-1","3-0"],"效果与转场|builtin.caustics@1":["1-2","3-0"],"效果与转场|builtin.wave-world@1":["1-2","3-0"],"效果与转场|builtin.particle-world@1":["1-2","3-0"],"效果与转场|builtin.shatter@1":["1-2","3-0"],"效果与转场|builtin.bevel-alpha@1":["1-2"],"效果与转场|builtin.bevel-edges@1":["1-2"],"效果与转场|builtin.radial-shadow@1":["1-2","3-0"],"效果与转场|builtin.cc-sphere@1":["1-2","3-1","3-0"],"效果与转场|builtin.cc-cylinder@1":["1-2","3-1","3-0"],"效果与转场|builtin.cc-environment@1":["1-2","3-1","3-0"],"效果与转场|builtin.cc-spotlight@1":["1-2","3-0"],"MotionFace|49e6587c":["1-2","4-0"],"MotionFace|c3dd989a":["1-2","3-0"],"MotionFace|04c45dbf":["1-2","3-0"],"MotionFace|c6e67628":["1-2","3-0"],"MotionFace|265b77cf":["1-2","3-0"],"MotionFace|fbcaa8f6":["1-2","3-0"],"MotionFace|5c3f18d4":["1-2","4-0","2-1"],"MotionFace|9242b5ee":["1-2","3-0"],"MotionFace|2295128d":["1-2","4-0"],"MotionFace|d88ddc90":["1-2","3-0"],"MotionFace|79762bd8":["1-2","3-0"],"MotionFace|f4807794":["1-2","2-2","3-0"],"MotionFace|1b0c4d12":["1-2","3-0"],"MotionFace|2f3b733d":["1-2","3-0"],"MotionFace|a589ef2a":["1-2","3-0"],"MotionFace|a4b4a21d":["1-2","2-1","3-0"],"MotionFace|5c19ba36":["1-2","3-0"],"MotionFace|0b5c2a71":["1-2","2-2","3-0"],"MotionFace|f4feef0f":["1-2","3-0"],"MotionFace|ad62a740":["1-2","2-2","3-0"],"MotionFace|e97a028b":["1-2","3-0"],"MotionFace|27b5c984":["1-2","2-2","3-0"],"MotionFace|daaaaa90":["1-2","2-2","3-0"],"MotionFace|6194d44d":["1-2","3-0"],"MotionFace|e137ecfd":["1-2","3-0"],"MotionFace|29079d7c":["1-2","3-0"],"MotionFace|836d722b":["1-2","2-2","3-0"],"MotionFace|2b32f19d":["1-2","4-0"],"MotionFace|19d29152":["1-2","3-0"],"MotionFace|1a8d74b3":["1-2","2-2","3-0"],"MotionFace|d66b030a":["1-2","2-2","3-0"],"MotionFace|af47b9f7":["1-2","3-0"],"MotionFace|ec94f480":["1-2","3-0"],"MotionFace|255e3138":["1-2","2-2","3-0"],"MotionFace|4d7f92ce":["1-2","2-2","3-0"],"MotionFace|4147b360":["1-2","2-2","3-0"],"MotionFace|7c2b8bb5":["1-2","2-2","3-0"],"MotionFace|ce5fc995":["1-2","2-2","3-0"],"MotionFace|76e411c3":["1-2","2-2","3-0"],"MotionFace|cd5e161f":["1-2","2-2","3-0"],"MotionFace|9fdeb690":["1-2","2-2","3-0"],"MotionFace|50765c72":["1-2","2-2","3-0"],"MotionFace|691cd076":["1-2","2-2","3-0"],"MotionFace|2791eb51":["1-2","2-2","3-0"],"MotionFace|5205aace":["1-2","2-2","3-0"],"MotionFace|171a0498":["1-2","2-2","3-0"],"MotionFace|558ab168":["1-2","2-2","3-0"],"MotionFace|ee91bbae":["1-2","2-2","3-0"],"MotionFace|39810e8a":["1-2","2-2","3-0"],"MotionFace|57961754":["1-2","3-1","3-0"],"MotionFace|12c4b8bf":["1-2","3-1","3-0"],"MotionFace|1f6419af":["1-2","2-2","3-0"],"MotionFace|3acf0ef6":["1-2","2-2","3-0"],"MotionFace|7866332b":["1-2","3-0"],"MotionFace|41c7c972":["1-2","3-0"],"MotionFace|86cf07ce":["1-2","3-0"],"MotionFace|b5668c83":["1-2","2-2","3-0"],"MotionFace|977d9a88":["1-2","2-2","3-0"],"MotionFace|e8855dfe":["1-2","2-2","3-0"],"MotionFace|0b5aea77":["1-2","2-2","3-0"],"MotionFace|6b84bbf5":["1-2","2-2","3-0"],"MotionFace|f88d6375":["1-2","2-2","3-0"],"MotionFace|3fb9f446":["1-2","2-2","3-0"],"MotionFace|e54f5672":["1-2","2-2","3-0"],"MotionFace|9a9fa65f":["1-2","3-0"],"MotionFace|9e188013":["1-2","2-2","3-0"],"MotionFace|8850561c":["1-2","2-2","3-0"],"MotionFace|60dc09c6":["1-2","3-0"],"MotionFace|6afd752d":["1-2","3-0"],"MotionFace|cf937642":["1-2","2-1","3-0"],"MotionFace|09393a17":["1-2","3-0"],"MotionFace|b8465a7b":["1-2","3-0"],"MotionFace|c7c779b1":["1-2","3-0"],"MotionFace|c6cf5711":["1-2","3-0"],"MotionFace|1e5c08ce":["1-2","3-0"],"MotionFace|88ad9830":["1-2","4-0"],"MotionFace|24c4cf6a":["1-2","2-1","3-0"],"MotionFace|0a1a589b":["1-2","2-2","3-0"],"MotionFace|8b292133":["1-2","4-0"],"MotionFace|9aafee99":["1-2","3-0"],"MotionFace|2ce87c62":["1-2","3-0"],"MotionFace|4d16d9f6":["1-2","3-1","3-0"],"MotionFace|ff76466d":["1-2","3-0"],"MotionFace|e42ebb41":["1-2","3-0"],"MotionFace|9924802d":["1-2","3-0"],"MotionFace|03764bc3":["1-2","3-0"],"MotionFace|d41bdf15":["1-2","3-0"],"MotionFace|80483dd8":["1-2","3-0"],"MotionFace|c5462447":["1-2","3-1","3-0"],"MotionFace|4fbe4ac3":["1-2","3-0"],"MotionFace|d6d4ea89":["1-2","2-2","3-0"],"MotionFace|821e2a7d":["1-2","3-0"],"MotionFace|029698a2":["1-2","3-0"],"MotionFace|bfa66bb1":["1-2","2-2","3-0"],"MotionFace|ad1b3f0a":["1-2","2-2","3-0"],"MotionFace|e3ee409a":["1-2","2-2","3-0"],"MotionFace|0b66f6e0":["1-2","2-2","3-0"],"MotionFace|e6cd1d8d":["1-2","2-2","3-0"],"MotionFace|bdde2b16":["1-2","3-0"],"MotionFace|942d7c76":["1-2","3-0"],"MotionFace|fcdd866d":["1-2","3-0"],"MotionFace|ac82ea9f":["1-2","3-0"],"MotionFace|6d626dbe":["1-2","4-0"],"MotionFace|a31f84eb":["1-2","3-0"],"MotionFace|d7c33042":["1-2","3-0"],"MotionFace|4cd33198":["1-2","2-2","3-0"],"MotionFace|772dd12b":["1-2","2-2","3-0"],"MotionFace|7f6a33d3":["1-2","2-2","3-0"],"MotionFace|56b2315a":["1-2","2-2","3-0"],"MotionFace|610805bb":["1-2","3-0"],"E 盘源码|001":["1-2","2-2","3-0"],"E 盘源码|002":["1-2","2-2","3-0"],"E 盘源码|003":["1-2","4-0","2-2"],"E 盘源码|004":["1-2","2-2","3-0"],"E 盘源码|005":["1-2","2-2","3-0"],"E 盘源码|006":["1-2","2-1","2-2","3-0"],"E 盘源码|007":["1-2","2-2","3-0"],"E 盘源码|008":["1-2","2-2","3-0"],"E 盘源码|009":["1-2","2-2","3-0"],"E 盘源码|010":["1-2","2-2","3-0"],"E 盘源码|011":["1-2","2-2","3-0"],"E 盘源码|012":["1-2","2-2","3-0"],"E 盘源码|013":["1-2","2-2","3-0"],"E 盘源码|014":["1-2","2-2","3-0"],"E 盘源码|015":["1-2","2-2","3-0"],"E 盘源码|016":["1-2","2-2","3-0"],"E 盘源码|017":["1-2","2-2","3-0"],"E 盘源码|018":["1-2","2-2","3-0"],"E 盘源码|019":["1-2","2-2","3-0"],"E 盘源码|020":["1-2","2-2","3-0"],"E 盘源码|021":["1-2","2-2","3-0"],"E 盘源码|022":["1-2","2-2","3-0"],"E 盘源码|023":["1-2","2-2","3-0"],"E 盘源码|024":["1-2","2-2","3-0"],"E 盘源码|025":["1-2","2-2","3-0"],"E 盘源码|026":["1-2","2-2","3-0"],"E 盘源码|027":["1-2","2-2","3-0"],"E 盘源码|028":["1-2","2-2","3-0"],"E 盘源码|029":["1-2","2-2","3-0"],"E 盘源码|030":["1-2","2-2","3-0"],"E 盘源码|031":["1-2","2-2","3-0"],"E 盘源码|032":["1-2","2-1","3-1","2-2","3-0"],"E 盘源码|033":["1-2","2-2","3-0"],"E 盘源码|034":["1-2","2-2","3-0"],"E 盘源码|035":["1-2","2-2","3-0"],"E 盘源码|036":["1-2","2-2","3-0"],"E 盘源码|037":["1-2","2-2","3-0"],"E 盘源码|038":["1-2","2-2","3-0"],"E 盘源码|039":["1-2","2-2","3-0"],"E 盘源码|040":["1-2","2-2","3-0"],"E 盘源码|041":["1-2","2-2","3-0"],"E 盘源码|042":["1-2","2-2","3-0"],"E 盘源码|043":["1-2","2-2","3-0"],"E 盘源码|044":["1-2","2-2","3-0"],"E 盘源码|045":["1-2","2-2","3-0"],"E 盘源码|046":["1-2","2-2","3-0"],"E 盘源码|047":["1-2","2-2","3-0"],"E 盘源码|048":["1-2","2-2","3-0"],"E 盘源码|049":["1-2","2-2","3-0"],"E 盘源码|050":["1-2","2-2","3-0"],"E 盘源码|051":["1-2","2-2","3-0"],"E 盘源码|052":["1-2","3-1","2-2","3-0"],"E 盘源码|053":["1-2","2-2","3-0"],"E 盘源码|054":["1-2","2-2","3-0"],"E 盘源码|055":["1-2","2-2","3-0"],"E 盘源码|056":["1-2","2-2","3-0"],"E 盘源码|057":["1-2","2-2","3-0"],"E 盘源码|058":["1-2","2-2","3-0"],"E 盘源码|059":["1-2","2-2","3-0"],"E 盘源码|060":["1-2","3-1","2-2","3-0"],"E 盘源码|061":["1-2","2-2","3-0"],"E 盘源码|062":["1-2","2-2","3-0"],"E 盘源码|063":["1-2","2-1","2-2","3-0"],"E 盘源码|064":["1-2","2-2","3-0"],"E 盘源码|065":["1-2","2-2","3-0"],"E 盘源码|066":["1-2","2-2","3-0"],"E 盘源码|067":["1-2","2-2","3-0"],"E 盘源码|068":["1-2","2-2","3-0"],"E 盘源码|069":["1-2","2-2","3-0"],"E 盘源码|070":["1-2","2-2","3-0"],"E 盘源码|071":["1-2","2-2","3-0"],"E 盘源码|072":["1-2","2-2","3-0"],"E 盘源码|073":["1-2","2-2","3-0"],"E 盘源码|074":["1-2","2-2","3-0"],"E 盘源码|075":["1-2","2-2","3-0"],"E 盘源码|076":["1-2","2-2","3-0"],"E 盘源码|077":["1-2","2-2","3-0"],"E 盘源码|078":["1-2","3-1","2-2","3-0"],"E 盘源码|079":["1-2","2-2","3-0"],"E 盘源码|080":["1-2","2-2","3-0"],"E 盘源码|081":["1-2","2-2","3-0"],"E 盘源码|082":["1-2","2-2","3-0"],"E 盘源码|083":["1-2","2-2","3-0"],"E 盘源码|084":["1-2","2-2","3-0"],"E 盘源码|085":["1-2","2-2","3-0"],"E 盘源码|086":["1-2","2-2","3-0"],"E 盘源码|087":["1-2","2-2","3-0"],"E 盘源码|088":["1-2","2-2","3-0"],"E 盘源码|089":["1-2","2-2","3-0"],"E 盘源码|090":["1-2","2-2","3-0"],"E 盘源码|091":["1-2","2-2","3-0"],"E 盘源码|092":["1-2","2-2","3-0"],"E 盘源码|093":["1-2","2-2","3-0"],"E 盘源码|094":["1-2","2-2","3-0"],"E 盘源码|095":["1-2","2-2","3-0"],"E 盘源码|096":["1-2","3-1","2-2","3-0"],"E 盘源码|097":["1-2","2-2","3-0"],"E 盘源码|098":["1-2","2-2","3-0"],"E 盘源码|099":["1-2","2-2","3-0"],"E 盘源码|100":["1-2","2-2","3-0"],"E 盘源码|101":["1-2","2-2","3-0"],"E 盘源码|102":["1-2","3-1","2-2","3-0"],"E 盘源码|103":["1-2","2-2","3-0"],"E 盘源码|104":["1-2","2-2","3-0"],"E 盘源码|105":["1-2","2-2","3-0"],"E 盘源码|106":["1-2","2-2","3-0"],"E 盘源码|107":["1-2","2-2","3-0"],"E 盘源码|108":["1-2","2-2","3-0"],"E 盘源码|109":["1-2","2-2","3-0"],"E 盘源码|110":["1-2","2-2","3-0"],"E 盘源码|111":["1-2","2-2","3-0"],"E 盘源码|112":["1-2","2-1","2-2","3-0"],"E 盘源码|113":["1-2","2-2","3-0"],"E 盘源码|114":["1-2","2-2","3-0"],"E 盘源码|115":["1-2","2-2","3-0"],"E 盘源码|116":["1-2","2-2","3-0"],"E 盘源码|117":["1-2","2-2","3-0"],"E 盘源码|118":["1-2","2-2","3-0"],"E 盘源码|119":["1-2","4-0","2-2"],"E 盘源码|120":["1-2","2-2","3-0"],"E 盘源码|121":["1-2","2-2","3-0"],"E 盘源码|122":["1-2","2-2","3-0"],"E 盘源码|123":["1-2","2-2","3-0"],"E 盘源码|124":["1-2","2-2","3-0"],"E 盘源码|125":["1-2","2-2","3-0"],"E 盘源码|126":["1-2","3-1","2-2","3-0"],"E 盘源码|127":["1-2","2-2","3-0"],"E 盘源码|128":["1-2","2-2","3-0"],"E 盘源码|129":["1-2","2-2","3-0"],"E 盘源码|130":["1-2","2-2","3-0"],"E 盘源码|131":["1-2","2-2","3-0"],"E 盘源码|132":["1-2","4-0","2-2"],"E 盘源码|133":["1-2","2-2","3-0"],"E 盘源码|134":["1-2","2-2","3-0"],"E 盘源码|135":["1-2","2-2","3-0"],"E 盘源码|136":["1-2","3-1","2-2","3-0"],"E 盘源码|137":["1-2","2-2","3-0"],"E 盘源码|138":["1-2","2-2","3-0"],"E 盘源码|139":["1-2","2-2","3-0"],"E 盘源码|140":["1-2","2-2","3-0"],"E 盘源码|141":["1-2","2-2","3-0"],"E 盘源码|142":["1-2","2-2","3-0"],"E 盘源码|143":["1-2","2-2","3-0"],"E 盘源码|144":["1-2","2-2","3-0"],"E 盘源码|145":["1-2","2-2","3-0"],"E 盘源码|146":["1-2","2-2","3-0"],"E 盘源码|147":["1-2","2-2","3-0"],"E 盘源码|148":["1-2","2-2","3-0"],"E 盘源码|149":["1-2","4-0","2-2"],"E 盘源码|150":["1-2","2-2","3-0"],"E 盘源码|151":["1-2","2-2","3-0"],"E 盘源码|152":["1-2","2-2","3-0"],"E 盘源码|153":["1-2","2-2","3-0"],"E 盘源码|154":["1-2","2-2","3-0"],"E 盘源码|155":["1-2","2-2","3-0"],"E 盘源码|156":["1-2","2-2","3-0"],"E 盘源码|157":["1-2","2-2","3-0"],"E 盘源码|158":["1-2","2-2","3-0"],"E 盘源码|159":["1-2","2-2","3-0"],"E 盘源码|160":["1-2","4-0","2-2"],"E 盘源码|161":["1-2","2-2","3-0"],"E 盘源码|162":["1-2","2-2","3-0"],"E 盘源码|163":["1-2","2-2","3-0"],"E 盘源码|164":["1-2","2-2","3-0"],"E 盘源码|165":["1-2","2-2","3-0"],"E 盘源码|166":["1-2","2-2","3-0"],"E 盘源码|167":["1-2","2-2","3-0"],"E 盘源码|168":["1-2","2-2","3-0"],"E 盘源码|169":["1-2","2-2","3-0"],"E 盘源码|170":["1-2","2-2","3-0"],"E 盘源码|171":["1-2","2-2","3-0"],"E 盘源码|172":["1-2","2-2","3-0"],"E 盘源码|173":["1-2","2-2","3-0"],"E 盘源码|174":["1-2","2-2","3-0"],"E 盘源码|175":["1-2","2-2","3-0"],"E 盘源码|176":["1-2","2-2","3-0"],"E 盘源码|177":["1-2","3-1","2-2","3-0"],"E 盘源码|178":["1-2","2-2","3-0"],"E 盘源码|179":["1-2","2-2","3-0"],"E 盘源码|180":["1-2","2-2","3-0"],"E 盘源码|181":["1-2","2-2","3-0"],"E 盘源码|182":["1-2","2-2","3-0"],"E 盘源码|183":["1-2","2-2","3-0"],"E 盘源码|184":["1-2","4-0","2-2"],"E 盘源码|185":["1-2","2-2","3-0"],"E 盘源码|186":["1-2","2-2","3-0"],"E 盘源码|187":["1-2","2-2","3-0"],"E 盘源码|188":["1-2","2-2","3-0"],"E 盘源码|189":["1-2","2-2","3-0"],"E 盘源码|190":["1-2","2-2","3-0"],"E 盘源码|191":["1-2","3-1","2-2","3-0"],"E 盘源码|192":["1-2","2-2","3-0"],"E 盘源码|193":["1-2","2-2","3-0"],"E 盘源码|194":["1-2","2-2","3-0"],"E 盘源码|195":["1-2","2-2","3-0"],"E 盘源码|196":["1-2","2-2","3-0"],"E 盘源码|197":["1-2","2-2","3-0"],"E 盘源码|198":["1-2","2-2","3-0"],"E 盘源码|199":["1-2","2-2","3-0"],"E 盘源码|200":["1-2","2-2","3-0"],"E 盘源码|201":["1-2","2-1","2-2","3-0"],"E 盘源码|202":["1-2","2-2","3-0"],"E 盘源码|203":["1-2","2-2","3-0"],"E 盘源码|204":["1-2","2-2","3-0"],"E 盘源码|205":["1-2","2-2","3-0"],"E 盘源码|206":["1-2","2-2","3-0"],"E 盘源码|207":["1-2","2-2","3-0"],"E 盘源码|208":["1-2","2-2","3-0"],"E 盘源码|209":["1-2","2-2","3-0"],"E 盘源码|210":["1-2","2-2","3-0"],"E 盘源码|211":["1-2","2-2","3-0"],"E 盘源码|212":["1-2","2-2","3-0"],"E 盘源码|213":["1-2","2-2","3-0"],"E 盘源码|214":["1-2","2-2","3-0"],"E 盘源码|215":["1-2","2-2","3-0"],"E 盘源码|216":["1-2","2-2","3-0"],"E 盘源码|217":["1-2","2-2","3-0"],"E 盘源码|218":["1-2","2-2","3-0"],"E 盘源码|219":["1-2","2-1","2-2","3-0"],"E 盘源码|220":["1-2","2-2","3-0"],"E 盘源码|221":["1-2","2-2","3-0"],"E 盘源码|222":["1-2","2-2","3-0"],"E 盘源码|223":["1-2","2-2","3-0"],"E 盘源码|224":["1-2","2-2","3-0"],"E 盘源码|225":["1-2","2-2","3-0"],"E 盘源码|226":["1-2","2-2","3-0"],"E 盘源码|227":["1-2","3-1","2-2","3-0"],"E 盘源码|228":["1-2","2-2","3-0"],"E 盘源码|229":["1-2","2-2","3-0"],"E 盘源码|230":["1-2","2-2","3-0"],"E 盘源码|231":["1-2","2-2","3-0"],"E 盘源码|232":["1-2","2-2","3-0"],"E 盘源码|233":["1-2","2-2","3-0"],"E 盘源码|234":["1-2","2-2","3-0"],"E 盘源码|235":["1-2","2-2","3-0"],"E 盘源码|236":["1-2","3-1","2-2","3-0"],"E 盘源码|237":["1-2","2-2","3-0"],"E 盘源码|238":["1-2","2-2","3-0"],"E 盘源码|239":["1-2","2-2","3-0"],"E 盘源码|240":["1-2","2-2","3-0"],"E 盘源码|241":["1-2","2-2","3-0"],"E 盘源码|242":["1-2","2-2","3-0"],"E 盘源码|243":["1-2","2-2","3-0"],"E 盘源码|244":["1-2","2-2","3-0"],"E 盘源码|245":["1-2","4-0","2-2"],"E 盘源码|246":["1-2","2-2","3-0"],"E 盘源码|247":["1-2","2-2","3-0"],"E 盘源码|248":["1-2","2-2","3-0"],"E 盘源码|249":["1-2","2-2","3-0"],"E 盘源码|250":["1-2","2-2","3-0"],"E 盘源码|251":["1-2","2-2","3-0"],"E 盘源码|252":["1-2","2-2","3-0"],"E 盘源码|253":["1-2","4-0","2-2"],"E 盘源码|254":["1-2","2-2","3-0"],"E 盘源码|255":["1-2","2-2","3-0"],"E 盘源码|256":["1-2","2-2","3-0"],"E 盘源码|257":["1-2","2-2","3-0"],"E 盘源码|258":["1-2","2-2","3-0"],"E 盘源码|259":["1-2","2-2","3-0"],"E 盘源码|260":["1-2","2-2","3-0"],"E 盘源码|261":["1-2","2-1","2-2","3-0"],"E 盘源码|262":["1-2","2-2","3-0"],"E 盘源码|263":["1-2","2-2","3-0"],"E 盘源码|264":["1-2","2-2","3-0"],"E 盘源码|265":["1-2","2-1","2-2","3-0"],"E 盘源码|266":["1-2","2-2","3-0"],"E 盘源码|267":["1-2","3-1","2-2","3-0"],"E 盘源码|268":["1-2","2-2","3-0"],"E 盘源码|269":["1-2","2-2","3-0"],"E 盘源码|270":["1-2","2-2","3-0"],"E 盘源码|271":["1-2","2-2","3-0"],"E 盘源码|272":["1-2","2-2","3-0"],"E 盘源码|273":["1-2","2-2","3-0"],"E 盘源码|274":["1-2","3-0"],"E 盘源码|275":["1-2","3-0"],"E 盘源码|276":["1-2","3-0"],"E 盘源码|277":["1-2","3-1","3-0"],"E 盘源码|278":["1-2","3-1","3-0"],"E 盘源码|279":["1-2","4-0"],"E 盘源码|280":["1-2","4-0","2-1"],"E 盘源码|附0282228_9b1f4b":["1-2","3-3","3-0"],"E 盘源码|附4f591c_1_iris3":["1-2","3-3","3-0"]},tags={'1-2':'四库选例','2-1':'视觉锚点','2-2':'模板改造','3-0':'动作与节奏','3-1':'三维与手机','3-2':'实录与素材','3-3':'人物与连戏','4-0':'字体与字幕','4-2':'音效与混音'};
 const keys=x=>x?.g==='我的素材'?['3-2']:route[x?.uid]||[];
 const valid=(x,id)=>keys(x).includes(id);
 const label=key=>tags[key]||'此分支';
 const reason=(x,id)=>{
  if(id==='5-1')return '封面由 AI 单独设计';
  if(id==='4-1')return '这里核对口播响度，不接收卡片';
  if(id==='4-0')return '仅接收文字或字幕动效';
  if(id==='4-2')return '仅接收音频处理组件';
  if(id==='3-1')return '仅接收三维或手机类素材';
  if(id==='2-1')return '仅接收转场类素材';
  if(id==='3-2')return '这里只接收个人原片或图片';
  return keys(x).length?'可放入 '+keys(x).map(label).join('、'):'此项仅供查阅'
 };
 let el,tag,icon,mode='',resetId=0,cycle=0,focus=null,currentItem=null;
 function box(){
  if(el?.isConnected)return;
  el=document.createElement('div');el.id='reelDock';el.setAttribute('role','status');
  el.innerHTML='<div class="rdBody"><i class="rdFill"></i><span class="rdThumb"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linejoin="round" stroke-width="1.6"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m10 9 5 3-5 3Z"/></svg></span><b class="rdText"></b><svg class="rdCheck" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 16l7 7L27 8" pathLength="1"/></svg></div><i class="rdSpark"></i>';
  document.body.append(el);tag=el.querySelector('b');icon=el.querySelector('.rdThumb')
 }
 function keyOf(n){return n?.dataset.pinTo||n?.dataset.leaf||n?.dataset.node||n?.dataset.group||n?.dataset.from}
 function tint(x){
  currentItem=x;const locked=deskTree.branchView().locked;
  for(const n of document.querySelectorAll('.targetLeaf,.twig[data-leaf],[data-pin-to],.pinGroup')){
   const ok=!locked&&valid(x,keyOf(n));
   n.classList.toggle('rdMuted',!ok);n.classList.toggle('rdReady',ok)
  }
 }
 function locate(n){
  const r=n?.getBoundingClientRect?.();
  const rail=n?.closest('.branchBin')?.getBoundingClientRect();
  let x=rail?(rail.left>220?rail.left-215:rail.right+8):r?(r.left>innerWidth*.52?r.left-216:r.right+9):innerWidth/2-106;
  el.style.left=Math.min(innerWidth-214,Math.max(5,x))+'px';
  el.style.top=Math.max(55,Math.min(innerHeight-77,r?r.top+r.height*.5-27:innerHeight-159))+'px'
 }
 function state(s,msg,ms=0){
  clearTimeout(resetId);mode=s;el.className=s;tag.textContent=msg;
  if(ms)resetId=setTimeout(()=>{detach();el.remove();mode=''},ms)
 }
 function hover(n,x,key){
  if(currentItem!==x)tint(x);
  if(!n){if(mode==='hovering'||mode==='denied'){el.remove();mode=''}focus=null;return false}
  const id=key||keyOf(n),locked=deskTree.branchView().locked,ok=!locked&&valid(x,id);
  if(focus===n&&(mode==='hovering'||mode==='denied')){locate(n);return ok}
  cycle++;detach();focus=n;box();locate(n);icon.style.backgroundImage=x?.img?'url("'+String(x.img).replaceAll('"','%22')+'")':'';
  icon.classList.toggle('rdImg',!!x?.img);
  state(ok?'hovering':'denied',locked?'已归档，仅供查看':ok?'松开指定 · '+label(id):reason(x,id));return ok
 }
 function reset(){
  for(const n of document.querySelectorAll('.rdMuted,.rdReady'))n.classList.remove('rdMuted','rdReady');
  currentItem=null;focus=null;
  if(['hovering','denied'].includes(mode)){el?.remove();mode=''}
 }
 const sleep=t=>new Promise(r=>setTimeout(r,t));
 let followKey='',scope='',tracked=null,tracking=0;
 function visible(n){
  if(!n?.isConnected||n.closest('.railMotion,[hidden]'))return false;
  const r=n.getBoundingClientRect();
  if(!r.width||r.right<=0||r.left>=innerWidth||r.bottom<50||r.top>=innerHeight)return false;
  const clip=n.closest('.branches,.map-viewport,.sheetScroll')?.getBoundingClientRect();
  return !clip||r.bottom>clip.top&&r.top<clip.bottom&&r.left<clip.right&&r.right>clip.left
 }
 function track(){
  tracking=0;
  if(!followKey||!el?.isConnected)return;
  if(!visible(tracked)||keyOf(tracked)!==followKey){
   tracked=Array.from(document.querySelectorAll(scope)).find(v=>keyOf(v)===followKey&&visible(v))
  }
  el.style.visibility=tracked?'':'hidden';
  if(tracked){
   locate(tracked);
   if(tracked.closest('.branchBin')?.getAnimations().some(a=>a.playState==='running'))reposition()
  }
 }
 function reposition(){
  if(followKey&&!tracking)tracking=requestAnimationFrame(track)
 }
 function detach(){
  if(tracking)cancelAnimationFrame(tracking);
  tracking=0;tracked=null;scope='';followKey='';
  if(el)el.style.visibility=''
 }
 function dismiss(){
  cycle++;clearTimeout(resetId);detach();reset();el?.remove();mode=''
 }
 document.addEventListener('scroll',reposition,true);
 window.addEventListener('resize',reposition);
 async function commit(key,x,book,where){
  const token=++cycle;
  detach();box();
  const candidates=where==='rail'?['.branchBin .targetLeaf']:where==='map'?['.twig[data-leaf]']:['[data-pin-to]','.pinGroup','.branchBin .targetLeaf','.twig[data-leaf]'];
  for(const q of candidates){
   const hit=Array.from(document.querySelectorAll(q)).find(v=>keyOf(v)===key&&visible(v));
   if(hit){tracked=hit;scope=q;followKey=key;break}
  }
  if(tracked){locate(tracked);reposition()}
  else if(where)el.style.visibility='hidden';
  else locate(null);
  icon.style.backgroundImage=x?.img?'url("'+String(x.img).replaceAll('"','%22')+'")':'';
  icon.classList.toggle('rdImg',!!x?.img);
  state('saving',x?.t||label(key));
  await sleep(530);
  let status='';for(let i=0;i<30;i++){
   if(token!==cycle)return;
   status=deskTree.dropStatus(book,key,x?.uid);
   if(status!=='pending')break;
   await sleep(110)
  }
  if(token!==cycle)return;
  if(status==='missing'){state('denied','选材已更改',1300);return}
  if(status!=='saved'){state('denied',status==='conflict'?'有分歧 · 待核对':'尚未写入本地文件',2300);return}
  state('saved','已指定',1830)
 }
 return {keys,valid,label,reason,tint,hover,reset,commit,dismiss}
})();

'use strict';
// 节点只保存思路与关联条目，不代表项目已经开工或验收。
const deskTree=(()=>{
const steps=[
 ['准备','开工前',[
 ['观众与选题','观众看完能做什么？','先确定一个具体任务。开头演出问题，讲清为什么这样做，再让观众看到操作和结果。','谁遇到了什么麻烦？用哪个真实案例演示？',['02','11']],
 ['开工与画幅','本期画幅有没有确认？','明确开工后确认画幅。竖版 3∶4 用 2880 × 3840，横版 4∶3 用 3840 × 2880，均为恒定 120 帧。上期的选择不沿用。','记下本期已经确认的规格。',['00','01','03']],
 ['复查旧错','这次容易在哪儿重犯？','查相似问题的前后版本。找出同一原因还会影响的镜头、素材或音轨，记下排查方法。','相关编号、同类位置、预防办法',['17','长期记忆','@禁止做','@长期记忆']],
 ['分工与复核','谁负责独立复核？','同一期保持一名独立监督员。参考学习、分镜、动态粗剪、成片分别核实，不能用脚本结果代替审看。','本期复核范围与待确认项',['04','开工与独立复核','项目思路树']]
 ]],
 ['取材','参考与选材',[
 ['参考片拆解','先追动作，再看字与声音','按原片时码记录运动、遮挡、交接帧和剪点。已完成双审的内容查档案，本期对照选中片段。','原片、起止时码、借鉴什么、怎样重做',['@参考片','05','06','参考库']],
 ['方法课','这个技巧适合哪一镜？','七条方法课与 MotionFace 补充课分别使用。把方法落在本期具体操作、动画和验证镜头中。','课程、时码与对应的操作',['@教学片','07','08','09','七课应用']],
 ['四库选例','四个库分别用在哪儿？','开场前五秒由 AI 独立选。拖入这里的素材指定给正文，不拖则由 AI 自选。四库分别核实授权和实际落点。','逐库记下条目、许可和拟用镜号。',['@Koda 灵感','@效果与转场','@MotionFace','@E 盘源码','四库与交付']],
 ['许可与来源','哪些东西可以放进交付版？','接口测试只说明能运行。分别核对代码、字体、音画和模型许可。MotionFace 从本地筛选，制作时再到站内核对。','原仓版本、许可范围、署名、需要替换的素材',['10','MotionFace','本地库操作','本机组件调用']]
 ]],
 ['分镜','脚本与分镜',[
 ['用途与验证','把步骤变成一次真实操作','先演用途和问题，再说清选择依据。每个关键动作都要给出屏幕反馈，最后验证结果。','遇到的问题 → 为什么这样选 → 操作 → 验证',['02','09','创作经验']],
 ['视觉锚点','上一镜的什么会留到下一镜？','从已出现的具体物体出发，用运动、形态或遮挡完成接力。模板内部、实录、片头和片尾也要查。','前镜锚点、运动轨迹、接手元素、交接帧',['锚点与模板','11','@效果与转场']],
 ['模板改造','已有工程能承担哪些动作？','先复用有权编辑的模板，再改镜头与节奏。自编动画尽量不超过 6%。分子、分母都按可见动画帧去重，补写组件也计入，静止时长不算。','原模板、重做部分、可见时间区间',['锚点与模板','本机组件调用','@Koda 灵感']],
 ['镜头分工','什么内容必须实录或实渲？','按镜头区分真实操作、动效、人物和三维。用同一时间线标动作、字幕、口播、音效和验证点。','镜号、主体动作、机位、素材、时长',['12','制作技术栈','@配套技能','项目思路树']]
 ]],
 ['画面','画面与动效',[
 ['动作与节奏','每次运动给观众带来了什么？','用 Remotion 编排主时间线，HyperFrames 制作动画层。主体、机位或反馈接力推进，关键操作留出看清的时间。','主体受力、镜头路径、停顿与剪点',['动效实作','制作技术栈','@配套技能']],
 ['三维与手机','怎样证明空间与材质可信？','涉及三维时，Three.js 或 Blender 建模，Cycles 逐帧终渲。手机画面逐台检查几何、屏幕贴图、反射与遮挡。','模型来源、实物对照角度、场景与渲染记录',['参赛与Cycles','15','16','18','19','21','24','25','机身核验']],
 ['实录与素材','哪里能看到操作结果？','按实际功能录到输入、执行和可验证反馈。需新录手机时才检查连接。截图、网址和软件标识另核。','需要录下的操作、关键反馈与遮挡范围',['10','22','23','26','27','@原件与工具']],
 ['人物与连戏','同一人物跨镜头是否一致？','有新增人物时，逐镜查身份、服装、视线、光位和衔接。对照选定原图与三视图，避免混用。','对应原图、机位与需要保持的细节',['13','14','Muse人物镜头','@原件与工具']]
 ]],
 ['精修','字幕与声音',[
 ['字体与字幕','字幕会挡住关键操作吗？','按语义、停留时间和主体位置安排字效。检查字形、断句、重要原文及安全区。','字号、停留、对齐点、不可遮挡区',['20','@字效']],
 ['口播响度','同一句台词，前后有何差别？','对照第 1、2、3、7 条学习片，偏响档参考第 7 条。标注台词区三秒短时中位约 −9.4 LUFS，导出真峰值不高于 −1 dBTP。','片段时码、实测值、清晰度与失真',['28','30','@禁止做']],
 ['音效与混音','哪些声音在抢口播？','按动作设计音效。重点听转场、句尾、重音和音量跳变，分轨处理后重测导出文件。','音乐避让、动作同步、需要复听的时码',['29','30','音画核查']]
 ]],
 ['交付','复核与交付',[
 ['动态粗剪','静音看得懂，只听也讲得清吗？','逐段对照原片、分镜和实际结果。同根因问题一起返工，再交原监督员复查。','退回位置、改动、同类排查和证据',['开工与独立复核','音画核查','创作经验']],
 ['封面','缩略图能看清结果吗？','封面单独设计，固定 3∶4。检查原图、缩略图、设备屏幕和角落，排除豆包相关元素。','主视觉、标题、屏幕内容与缩略图检查',['31','@原件与工具']],
 ['成片与导出','逐项验收实际交付文件','无水印 MP4，HEVC/H.265、AAC、恒定 120 帧。复核本期画幅、四库时码、授权、全片锚点和最终声画。','导出文件、实测参数、复核结论与遗留问题',['32','四库与交付','音画核查']],
 ['返工与复盘','下一期要避免重犯什么？','只把实际影片问题记进纠错。按同一编号和轮次保存前后版本、原因、改法和验证，单期意见保留边界。','问题编号、修改前后、同类位置、实测结果',['17','长期记忆','@禁止做','@长期记忆']]
 ]]
];
if(!FrameDesk.local){
 steps[1][2][2]=['风格选例','哪些素材有助于讲明白？','从示例和自己的素材挑选。标注来源、改法和拟用镜头。','选例、许可和镜号',['@我的素材']];
 steps[4][2][1]=['口播响度','能听清每一个关键词吗？','用分轨、耳机和外放复核人声，留出动态余量。','音量、齿音、音乐与留白',[]];
 steps.forEach(s=>s[2].forEach(n=>{n[4]=n[4].filter(k=>!k.startsWith('@')||['@我的素材','@Koda 灵感','@效果与转场','@MotionFace','@E 盘源码'].includes(k))}))
}
const storage='studio.thought-tree.1';
let data={books:[{id:'default',name:'',notes:{},extra:[],pins:{},step:0,leaf:'0-0'}],current:'default'};
try{const t=JSON.parse(localStorage.getItem(storage));if(Array.isArray(t?.books)&&t.books.some(b=>b.id===t.current))data=t}catch{}
let expanded=false,editing='',saveOK=true,projects=window.STORY_PROJECTS||[];
const current=()=>data.books.find(b=>b.id===data.current);
const project=()=>projects.find(p=>p.id===data.current);
// 命名由 Codex 在本机助手中按草稿编号或项目编号完成。显示占位不回写为标题。
function bookName(book){
 if(book.name)return book.name;
 const unnamed=data.books.filter(b=>!b.name&&!b.id.startsWith('job-'));
 if(book.id.startsWith('job-'))return '项目选题待定';
 return '选题待定'+(unnamed.length>1?' · '+String(unnamed.indexOf(book)+1).padStart(2,'0'):'')
}
const link=true;
const revKey=storage+'.revision',pendingKey=storage+'.pending';
const owner=Date.now().toString(36)+'-'+Math.random().toString(36).slice(2),extraKey=storage+'.unsaved.'+owner;
const readLocal=k=>{try{return localStorage.getItem(k)}catch{return null}};
let rev=Number(readLocal(revKey)||0),dirty=!!readLocal(pendingKey),busy=false,loaded=false,conflict=false,timer=0,stamp='',synced=false;
const statusText=()=>conflict?'已保留分歧副本，待 Codex 核对':!link||!synced?(saveOK?'本地缓存 · 正在重试':'未保存，请导出'):dirty?'正在写入本地文件':rev?'已存本地文件':'本地文件已连接';
function syncBadge(){
 const saved=!!link&&synced&&!dirty&&!conflict;
 const text=saved?(rev?'已存本地':'已连接本地'):conflict?'已留两版 · 待核':!link||!synced?(saveOK?'本地缓存':'保存失败'):'保存中…';
 return '<span class="treeSync '+(saved?'saved':'')+'" title="'+esc(statusText())+'" aria-label="'+esc(statusText())+'">'+text+'</span>'
}
function label(){const sync=document.querySelector('#treeStore');if(sync)sync.innerHTML=syncBadge();const e=document.querySelector('#noteState');if(e)e.textContent=statusText();const bin=document.querySelector('.binProject select');if(bin)bin.title=statusText()}
const initialPending=readLocal(pendingKey),initialSnapshot=readLocal(storage);
function mine(){
 const token=readLocal(pendingKey);
 return !token||token===owner||token===initialPending&&readLocal(storage)===initialSnapshot
}
function cache(){
 try{
  const raw=JSON.stringify(data);
  if(!mine()){
   if(dirty)localStorage.setItem(extraKey,JSON.stringify({rev,data,base:baseline,time:Date.now()}));else localStorage.removeItem(extraKey);
   saveOK=true;return
  }
  localStorage.setItem(storage,raw);localStorage.setItem(revKey,String(rev));
  if(dirty){localStorage.setItem(pendingKey,owner);localStorage.setItem(baseKey,JSON.stringify({rev,data:baseline}))}
  else{localStorage.removeItem(pendingKey);localStorage.removeItem(baseKey)}
  localStorage.removeItem(extraKey);saveOK=true
 }catch{saveOK=false}
}
function hasDraft(b){return b.id!=='default'||b.name||b.extra.length||Object.values(b.notes).some(Boolean)||Object.values(b.pins).some(a=>a.length)}
// 用上次双方一致的版本判断改动范围。保留分支内的顺序，绝不把两份重排直接拼起来。
const same=(a,b)=>{
 if(a===b)return true;
 if(!a||!b||typeof a!=='object'||typeof b!=='object'||Array.isArray(a)!==Array.isArray(b))return false;
 const keys=Object.keys(a);
 return keys.length===Object.keys(b).length&&keys.every(k=>Object.hasOwn(b,k)&&same(a[k],b[k]))
};
const clone=value=>value==null?value:structuredClone(value);
const byId=list=>new Map(list.map(row=>[row.id,row]));
function mergeChanges(base,local,server){
 if(!base||!server)return null;
 function choose(a,b,c,combine){
  if(same(b,c)||same(a,b))return c;
  if(same(a,c))return b;
  if(combine)return combine(a,b,c);
  throw Error('不同修改')
 }
 function cards(a=[],b,c){
  if(!b||!c||!same(a,b.slice(0,a.length))||!same(a,c.slice(0,a.length)))throw Error('顺序有分歧');
  const additions=b.slice(a.length),incoming=c.slice(a.length);
  if(additions.some(id=>incoming.includes(id)))throw Error('同一批次顺序有分歧');
  return [...c,...additions]
 }
 function fields(a,b,c,combine){
  const result={};
  for(const k of new Set([...Object.keys(b),...Object.keys(c)])){
   const value=choose(a[k],b[k],c[k],combine);
   if(value!==undefined)Object.defineProperty(result,k,{value,enumerable:true,writable:true,configurable:true})
  }
  return result
 }
 function rows(a,b,c,combine){
  const before=byId(a),mine=byId(b),remote=byId(c),result=[];
  for(const k of new Set([...remote.keys(),...mine.keys()])){
   const v=choose(before.get(k),mine.get(k),remote.get(k),combine);if(v)result.push(v)
  }
  return result
 }
 function book(a,b,c){
  if(!a||!b||!c)throw Error('草稿已变化');
  const name=choose(a.name,b.name,c.name);
  const extra=rows(a.extra,b.extra,c.extra);
  const notes=fields(a.notes,b.notes,c.notes),pins=fields(a.pins,b.pins,c.pins,cards);
  // 同一素材被从同一个分支分别移向两处时，不猜测最终归属。
  if(!same(a.pins,b.pins)&&!same(a.pins,c.pins)){
   const loc=(p,id)=>Object.keys(p).filter(k=>p[k].includes(id)).sort();
   for(const [k,old] of Object.entries(a.pins))for(const id of old){
    if(!(b.pins[k]||[]).includes(id)&&!(c.pins[k]||[]).includes(id)&&!same(loc(b.pins,id),loc(c.pins,id)))throw Error('移动位置有分歧')
   }
  }
  for(const row of a.extra)if(!extra.some(n=>n.id===row.id)&&(notes[row.id]||pins[row.id]?.length))throw Error('修改了已移除的分支');
  const focus=b.leaf!==a.leaf?b:c;
  return {id:a.id,name,extra,notes,pins,step:focus.step,leaf:focus.leaf}
 }
 try{
  const books=rows(base.books,local.books,server.books,book);
  const target=local.current===base.current?server.current:local.current;
  if(!books.some(b=>b.id===target))return null;
  return clone({books,current:target})
 }catch{return null}
}


const baseKey=storage+'.base';
const loadJSON=key=>{try{return JSON.parse(readLocal(key))}catch{return null}};
const initialBase=loadJSON(baseKey);
let baseline=dirty?(initialBase?.rev===rev?initialBase.data:null):clone(data);
let redraw=false,retryAfter=0,lastProbe=0,dirtySeq=0;
function attachment(id=data.current){
 return projects.find(p=>p.draft&&p.draft===id)
}
function readOnly(id=data.current){
 return !!attachment(id)||!!projects.find(p=>p.id===id&&p.delivered)
}
function dirLabel(b){
 const ref=attachment(b.id);
 return (ref?'原草稿 · ':readOnly(b.id)?'已交付 · ':b.id.startsWith('job-')?'项目 · ':'')+bookName(b)+(b.id.startsWith('job-')?' / '+b.id.slice(4,10):'')
}
function emptyDraft(){return {id:uid(),name:'',step:0,leaf:'0-0',notes:{},pins:{},extra:[]}}
function attach(){
 for(const p of projects){
  if(!data.books.some(b=>b.id===p.id))data.books.push({id:p.id,name:p.name.slice(0,150),step:0,leaf:'0-0',notes:{},extra:[],pins:{}})
 }
 // 空草稿不能按项目更新时间猜测用途。正式开工、交付和恢复均使用主创写入的明确目标。
}
attach();
if(!dirty)baseline=clone(data);
async function send(body){return FrameDesk.call('tree',body)}
async function reconnect(){return true}
async function finish(){
 for(let i=0;i<35;i++){
   if(!dirty&&!busy)return true;
   if(!busy)await pump();
   await new Promise(r=>setTimeout(r,60));
 }
 return !dirty&&!busy
}
function dropStatus(book,key,uid){
 if(conflict)return 'conflict';
 if(!data.books.find(b=>b.id===book)?.pins[key]?.includes(uid))return 'missing';
 return link&&synced&&!busy&&!dirty?'saved':'pending'
}
function persist(){
 const mode=document.querySelector('#thoughtMap .rdMode');
 if(mode)mode.textContent=(approvedCount()?'已指定 '+approvedCount()+' 项 · AI 补齐正文':'正文由 AI 选材')+'　/　开场由 AI 决定';
 dirtySeq++;dirty=true;cache();label();clearTimeout(timer);
 timer=setTimeout(pump,130)
}
function held(){
 return !!(editing||workShelf.busy()||filmDesk.busy()||document.querySelector('dialog[open]')||
 document.activeElement?.matches('input:not([readonly]),textarea:not([readonly]),[contenteditable=true]'))
}
function repaint(){
 if(held())return false;
 const opened=pinBoard.visible(),old=document.querySelector('#branchSheet')?.dataset.book;
 if(document.querySelector('#thoughtMap')){
  render();if(opened&&old===data.current)pinBoard.open()
 }else{
  if(opened&&old!==data.current)pinBoard.close();
  else if(opened)pinBoard.follow();
  workShelf.sync()
 }
 return true
}
function adopt(remote,info){
 const oldBook=data.current,before=current();
 const next=info.projects||projects,prior=new Map(projects.map(p=>[p.id,p]));
 const signal=next.find(p=>p.focusId&&p.focusId!==prior.get(p.id)?.focusId&&p.focusTarget&&(!remote||p.focusTarget===remote.current));
 const requested=!!signal;
 if(loaded&&!remote&&signal&&data.books.some(b=>b.id===signal.focusTarget))data.current=signal.focusTarget;
 if(info.projects){
  if(!same(projects,next))redraw=true;
  projects=next;stamp=info.stamp;
 }
 if(remote){
  const mine=remote.books.find(b=>b.id===oldBook);
  const justLocked=readOnly(oldBook)&&!prior.get(oldBook)?.delivered&&![...prior.values()].some(v=>v.draft===oldBook);
  if(loaded&&mine&&!requested&&!justLocked){
   remote.current=oldBook;
   if(leaves(before.step,mine).some(n=>n.id===before.leaf)){mine.step=before.step;mine.leaf=before.leaf}
  }
  data=remote;redraw=true
 }
 for(const p of projects){
  const b=data.books.find(row=>row.id===p.id);
  if(b&&p.name&&(!b.name||b.name===prior.get(p.id)?.name))b.name=p.name
 }
 attach();
 if(!leaves(current().step).some(n=>n.id===current().leaf))current().leaf=leaves(current().step)[0].id;
 rev=info.rev;loaded=true;baseline=clone(data);cache()
}
async function reconcile(){
 // 老助手可能没有返回主版本。始终重读确切版本和项目索引，不用空值覆盖本地。
 const latest=await send({action:'read',rev:-1,stamp:''});
 if(held())return false;
 const remote=latest.data;
 if(!remote)return false;
 const result=mergeChanges(baseline,data,remote);
 const locked=result&&result.books.some(b=>{
  const protectedBook=latest.projects?.some(p=>p.id===b.id&&p.delivered||p.draft===b.id);
  if(!protectedBook)return false;
  const r=remote.books.find(v=>v.id===b.id);
  return !r||['name','notes','extra','pins'].some(k=>!same(b[k],r[k]))
 });
 if(result&&!locked){
  // 正式切换时，保持选材在原来的编号内，不把未同步材料猜作新一期内容。
  const focus=latest.projects?.some(p=>p.focusId&&p.focusTarget===remote.current&&projects.find(prev=>prev.id===p.id)?.focusId!==p.focusId);
  if(focus)result.current=remote.current;
  const newBase=clone(remote);
  dirty=!same(result,remote);adopt(result,latest);
  baseline=newBase;cache();return true
 }
 // 不相容的顺序或笔记修改，交给原来的本机助手作独立备份，使用 -1 防止覆盖。
 const now=dirtySeq,backup=await send({action:'save',rev:-1,data});
 if(now!==dirtySeq||held())return false;
 if(!backup.conflict&&backup.rev!==latest.rev)return false;
 conflict=!!backup.conflict;dirty=false;adopt(remote,latest);
 if(conflict)workShelf.message?.('同一处有不同修改，已保留两版，等待 Codex 核对');
 return true
}
async function recoverWindows(){
 if(!loaded||!link||dirty||held())return;
 try{
  for(const key of Object.keys(localStorage)){
   if(key===extraKey||!key.startsWith(storage+'.unsaved.'))continue;
   const raw=readLocal(key),item=JSON.parse(raw);
   if(!item?.data||(item.time&&Date.now()-item.time<20000))continue;
   const out=await send({action:'save',rev:item.rev,data:item.data,probe:true});
   if(out.conflict&&!out.locked){
    const combined=item.base&&out.data&&mergeChanges(item.base,item.data,out.data);
    const saved=await send({action:'save',rev:combined?out.rev:-1,data:combined||item.data});
    if(saved.conflict)conflict=true
   }else if(out.locked)conflict=true;
   if(readLocal(key)===raw)localStorage.removeItem(key)
  }
 }catch{}
}
let nextRecovery=0;
async function pump(){
 if(busy)return;
 busy=true;
 try{
  if(!link||retryAfter){
   if(!link||Date.now()>=retryAfter){
    const connected=await reconnect();
    if(!connected&&!link)return;
    retryAfter=0
   }else return
  }
  if(!loaded||!dirty){
   const out=await send({action:'read',rev:loaded?rev:-1,stamp});
   if(!dirty&&held()&&(out.data||out.projects))return;
   if(!dirty){
    if(out.data){
     if(!loaded&&!rev){
      const old=data.books.filter(b=>!b.id.startsWith('job-')&&hasDraft(b));
      for(const b of old){
       const existing=out.data.books.find(x=>x.id===b.id);
       if(existing&&same(existing.notes,b.notes)&&existing.name===b.name&&same(existing.extra,b.extra)&&same(existing.pins,b.pins))continue;
       out.data.books.push(existing?{...b,id:uid(),name:(b.name||'旧笔记')+'（原浏览器）'}:b);dirty=true
      }
     }
     adopt(out.data,out)
    }else if(!loaded||out.projects){
     if(!out.rev&&data.books.some(b=>!b.id.startsWith('job-')&&hasDraft(b)))dirty=true;
     adopt(null,out)
    }
   }else if(!loaded&&rev===out.rev){loaded=true}
  }
  if(dirty){
   const copy=clone(data),seq=dirtySeq;
   const out=await send({action:'save',rev,data:copy,probe:true});
   if(out.conflict){
    if(!await reconcile())return
   }else{
    rev=out.rev;baseline=copy;dirty=seq!==dirtySeq;cache()
   }
  }
  synced=true;
  if(redraw&&repaint())redraw=false;
  if(Date.now()>nextRecovery&&loaded&&!dirty&&!held()){nextRecovery=Date.now()+30000;await recoverWindows()}
 }catch{synced=false;retryAfter=Date.now()+900}
 finally{
  busy=false;label();
  if(link&&dirty&&!held()&&synced)timer=setTimeout(pump,180)
 }
}
setTimeout(pump,0);
setInterval(pump,4500);
document.addEventListener('focusout',()=>{if(redraw||!loaded||dirty)setTimeout(pump,60)});
window.addEventListener('focus',pump);
window.addEventListener('pageshow',e=>{if(e.persisted)pump()});
window.addEventListener('pagehide',()=>{
 if(dirty&&link&&!busy&&loaded)send({action:'save',rev,data,probe:true},true).catch(()=>{})
});


function autoNote(l){
 const p=project();if(!p)return '';
 const txt=[p.facts[l.id],p.decisions[l.id]].filter(Boolean).join('\n');
 if(!txt)return '';
 return '<div class="auto-entry"><strong>本期记录</strong><p>'+esc(txt)+'</p></div>'
}
function jobHead(){
 const p=project(),ref=attachment();
 if(ref)return '<div class="job-summary"><strong>原草稿 · 只读</strong><span>已保留开工前版本。关联项目　'+esc(ref.name)+'</span></div>';
 if(!p)return '';
 return '<div class="job-summary"  title="'+esc(p.path)+'"><strong>'+esc(p.delivered?'已交付 · 只读':p.status)+'</strong><span>'+esc(p.changed&&!p.delivered?'选材已更新，待 Codex 复核':'下一步　'+p.next)+'</span><small>'+esc(p.updated.replace('T',' ').slice(0,16))+' · '+esc(p.id.slice(4,12))+'</small></div>'
}

const uid=()=>Date.now().toString(36)+'-'+Math.random().toString(36).slice(2,9);
function leaves(s,book=current()){
 return [...steps[s][2].map(([name,title,tip,placeholder,refs],i)=>({id:s+'-'+i,name,title,tip,placeholder,refs})),...book.extra.filter(v=>v.step===s).map(n=>({...n,title:n.name,tip:'',placeholder:'在这里写下这条分支的具体想法。',refs:[],custom:true}))]
}
function selected(){const book=current(),arr=leaves(book.step);return arr.find(x=>x.id===book.leaf)||arr[0]}
const lookup=k=>by('制作要求',k);
function approvedCount(){
 const b=current();return orderedKeys().reduce((n,key)=>n+(b.pins[key]||[]).filter(uid=>ReelDrop.valid(pinItem(uid),key)).length,0)
}
function candidates(){
 const ids=new Set(orderedKeys().flatMap(key=>(current().pins[key]||[]).filter(id=>ReelDrop.valid(pinItem(id),key))));
 return [...ids].map(pinItem).filter(Boolean)
}
let available;
const pinItem=id=>{
 if(!available)available=new Map(all.filter(x=>!x.memory&&isActive(x)).map(x=>[x.uid,x]));
 return available.get(id)
};
const textKey=k=>k.startsWith('@')?display(k.slice(1)):lookup(k)?.t;
function refButtons(links){
 return links.map(k=>{const jump=k.startsWith('@'),n=jump?null:lookup(k);if(!jump&&!n)return '';
 return '<button class="ref-link" '+(jump?'data-go="'+esc(k.slice(1))+'"':'data-open="'+n.i+'"')+'>'+icon(jump?glyph(k.slice(1)):'book',15)+'<span>'+esc(textKey(k))+'</span>'+icon('next',14)+'</button>'}).join('')
}
function inspector(){
 const b=current(),l=selected(),s=b.step,notes=b.notes[l.id]||'',p=project();
 const num=b.pins[l.id]?.length||0;
 const actions='<div class="noteTools"><button class="mm-add" data-tree="add" title="在当前阶段添加分支">'+icon('plus',13)+'添加分支</button>'+
  (l.custom?'<button data-tree="editLeaf" aria-label="编辑分支">'+icon('edit',13)+'编辑分支</button>':'')+
  (!b.id.startsWith('job-')?'<button class="dropDraft" data-tree="dropDraft" title="仅删除当前草稿，需要再次确认">删除草稿…</button>':'')+'</div>';
 return '<div class="topicCue"><h3>'+esc(l.title)+'</h3>'+(l.tip?'<p>'+esc(l.tip)+'</p>':'')+
  (l.refs.length?'<div class="ref-list">'+refButtons(l.refs)+'</div>':'<button class="ref-link" data-go="我的收藏">'+icon('heart',15)+'<span>从收藏里选素材</span>'+icon('next',15)+'</button>')+'</div>'+
  '<div class="noteColumn">'+autoNote(l)+'<div class="branch-note"><label for="treeNote">补充笔记</label><small id="noteState">'+esc(statusText())+'</small><textarea id="treeNote" rows="2" placeholder="可选，修改会自动保存">'+esc(notes)+'</textarea></div></div>'+
  '<div class="noteExtras">'+(num?'<button type="button" class="jumpPicks" data-show-picks>查看 '+num+' 项选材'+icon('arr',14)+'</button>':'')+
  '<details class="noteManage"><summary>更多操作</summary>'+actions+'</details></div>'
}

function editor(){
 if(!['add','editLeaf'].includes(editing))return '';
 const edit=editing==='editLeaf';
 return '<form id="treeForm"><label for="treeName">'+(edit?'修改分支名称':'添加自定义分支')+'</label><input id="treeName" value="'+esc(edit?selected().name:'')+'" maxlength="72" autocomplete="off" required placeholder="分支名称"><button class="primary" type="submit" id="treeSubmit">保存</button><button class="ghost" type="button" data-tree="cancel">取消</button>'+(edit?'<button type="button" class="discard" data-tree="remove">删除分支</button>':'')+'</form>'
}
function treeHTML(){
 const b=current();
 return '<div class="tree-heading"><h1>制作思路树<span>.</span></h1><select id="bookSelect" aria-label="切换选题" title="切换选题，名称由 Codex 根据本期内容更新">'+data.books.map(d=>'<option value="'+esc(d.id)+'" '+(d===b?'selected':'')+'>'+esc(dirLabel(d))+'</option>').join('')+'</select><span class="rdMode" title="开头前五秒始终由 AI 独立选材。拖入的素材用于五秒后的正文。">'+(approvedCount()?'已指定 '+approvedCount()+' 项 · AI 补齐正文':'正文由 AI 选材')+'　/　开场由 AI 决定</span><div class="tree-actions"><span class="mapInfo"><span id="mapCount"></span><span id="treeStore">'+syncBadge()+'</span></span><button data-tree="export" title="导出思路树与笔记" class="line-btn">'+icon('export',16)+'导出笔记</button><button data-tree="expand" class="line-btn" aria-pressed="'+expanded+'">'+icon(expanded?'unfold':'fold',16)+(expanded?'退出大图':'放大画布')+'</button></div></div>'+editor()+jobHead()+
 viewportHTML()
}
// jsMind computes node locations, branch paths and collapsed layouts.
// The workspace is the owner of projects, notes, attachments and editable labels.
const palette=Array.from({length:6},()=>['#383730','#efeee7','#302e28']);
const marks=[
 'M12 3a9 9 0 1 0 9 9M12 7a5 5 0 1 0 5 5m-5 0 8-8m-3 1 1 2 3 1',
 'M3 5h18v14H3z M7 5v14M17 5v14M3 10h4M3 14h4M17 10h4M17 14h4',
 'M4 4h16v16H4zM4 10h16M11 10v10',
 'M12 2 3 7v10l9 5 9-5V7L12 2Zm0 10L3 7m9 5 9-5m-9 5v10',
 'M3 10v4m4-8v12m5-15v18m5-14v10m4-7v4',
 'M20 13v6H4v-6M12 15V3m-5 5 5-5 5 5'
];
const mapIcon=(d,size=16)=>'<svg aria-hidden="true" width="'+size+'" height="'+size+'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="'+d+'"/></svg>';
const moving=true;
const spool='<b class="reel" aria-hidden="true"><b class="standin"><i></i><i></i><i></i><i></i><i></i><i></i><b></b></b></b>';
const SVG_NS='http://www.w3.org/2000/svg';
const idsFor=(el)=>[...el.querySelectorAll('jmnode,jmexpander')].filter(x=>x.style.display!=='none'&&x.style.visibility!=='hidden');
function pathList(){
 const {model,el}=activeMap;
 const visible=Object.values(model.mind.nodes).filter(n=>!n.isroot&&model.layout.is_visible(n));
 const graph=el.querySelector('svg.jsmind');
 const paths=Array.from(graph.querySelectorAll(':scope > path:not(.runner)'));
 if(paths.length!==visible.length)return [];
 return paths.map((p,i)=>{
  const n=visible[i],s=n.data.s;
  p.dataset.id=n.id;p.dataset.level=n.data.leaf==null?'primary':'child';
  p.dataset.s=s;
  if(n.data.leaf!=null)p.dataset.routeLeaf=n.data.leaf;
  p.style.setProperty('--route',palette[s][0]);
  p.setAttribute('pathLength','100');
  return p
 })
}
function snapshotMap(){
 const {el}=activeMap;
 const pos=new Map(idsFor(el).map(n=>[n.tagName+n.getAttribute('nodeid'),[parseFloat(n.style.left),parseFloat(n.style.top)]]));
 const paths=new Map(pathList().map(p=>[p.dataset.id,p.getAttribute('d')]));
 return {pos,paths,transform:el.style.transform}
}
function illuminate(start=0){
 const {el}=activeMap,b=current(),node=selected();
 const board=el.closest('.map-board');
 board.classList.toggle('is-still',!moving);
 board.style.setProperty('--beam',palette[b.step][0]);
 const graph=el.querySelector('svg.jsmind');
 for(const old of graph.querySelectorAll('.runner'))old.remove();
 const paths=pathList();
 for(const p of paths){
  const main=p.dataset.level==='primary',lit=+p.dataset.s===b.step;
  const focus=lit&&(main||p.dataset.routeLeaf===node.id);
  p.classList.toggle('focused',focus);p.classList.toggle('family',lit);
  if(!moving||!focus&&!main)continue;
  const pulse=document.createElementNS(SVG_NS,'path');
  const delay=focus?start+(main?0:670):start+80+Number(p.dataset.s)*530;
  pulse.setAttribute('d',p.getAttribute('d'));pulse.setAttribute('stroke-linecap','round');
  pulse.setAttribute('pathLength','100');pulse.setAttribute('fill','none');
  pulse.setAttribute('stroke',focus?'#ffbc49':'#171716');
  pulse.setAttribute('stroke-width',main?(focus?'3.0':'2.1'):'2.2');
  pulse.setAttribute('class',focus?'runner lit':'runner');
  pulse.style.setProperty('--route',palette[p.dataset.s][0]);
  pulse.style.animationDelay=delay+'ms';graph.appendChild(pulse)
 }
}
function animateNodes(old){
 const {el}=activeMap;
 if(!moving){illuminate();return}
 const paths=pathList(),ease='cubic-bezier(.21,.76,.24,1)';
 if(old&&old.transform!==el.style.transform)el.animate([{transform:old.transform},{transform:el.style.transform}],{duration:340,easing:ease});
 for(const p of paths){
  const from=old?.paths.get(p.dataset.id),to=p.getAttribute('d');
  if(from){
   if(from!==to)p.animate([{d:'path("'+from+'")'},{d:'path("'+to+'")'}],{duration:340,easing:ease})
  }else{
   p.animate([{strokeDasharray:'100 100',strokeDashoffset:100},{strokeDasharray:'100 100',strokeDashoffset:0}],{delay:old?45:(p.dataset.level==='primary'?30:245)+Number(p.dataset.s)*26,duration:old?260:440,easing:ease,fill:'backwards'})
  }
 }
 for(const n of idsFor(el)){
  const id=n.getAttribute('nodeid'),pos=old?.pos.get(n.tagName+id);
  if(pos){
   const dx=pos[0]-parseFloat(n.style.left),dy=pos[1]-parseFloat(n.style.top);
   if(dx||dy)n.animate([{translate:dx+'px '+dy+'px'},{translate:'0px 0px'}],{duration:340,easing:ease})
  }else{
   const stage=id.startsWith('stage'),root=id==='topic',k=id.match(/\d+/);
   const t=old?80:root?0:(stage?120:305)+Number(k?.[0]||0)*26;
   const start=root?0:(Number(k?.[0]||0)<3?7:-7);
   n.animate([{opacity:0,translate:start+'px 0',scale:root ? .8 : .96},{opacity:1,translate:'0 0',scale:1}],{delay:t,duration:root?470:280,easing:ease,fill:'backwards'})
  }
 }
 illuminate(old?360:650)
}
let lastMapBook='';


const visibility=new IntersectionObserver(entries=>{
 for(const {target,isIntersecting} of entries)if(target===activeMap?.port)target.classList.toggle('out-of-view',!isIntersecting)
});
function followBranch(port){
 visibility.disconnect();visibility.observe(port);
 function highlight(btn){
  for(const path of port.querySelectorAll('path[data-level]')){
   const d=path.dataset,hit=btn&&d.s===btn.dataset.step&&(d.level==='primary'||btn.dataset.leaf===d.routeLeaf);
   path.classList.toggle('trace',!!hit)
  }
 }
 for(const [enter,leave] of [['pointerover','pointerout'],['focusin','focusout']]){
  port.addEventListener(enter,e=>{
   const btn=e.target.closest('[data-step]');
   if(btn&&!btn.contains(e.relatedTarget))highlight(btn)
  });
  port.addEventListener(leave,e=>{
   const btn=e.target.closest('[data-step]');
   if(btn&&!btn.contains(e.relatedTarget))highlight(null)
  })
 }
}


let openingAt=0;
// 普通视图和大图分别记住每个选题的缩放与平移。重绘只替换节点，分支收放状态两边共享。
const mapViews=new Map(),largeViews=new Map();
let view,activeMap;
function getView(){
 const key=current().id;
 if(!mapViews.has(key))mapViews.set(key,{dx:0,dy:0,factor:1,fold:new Set()});
 const base=mapViews.get(key);
 if(!expanded)return base;
 if(!largeViews.has(key))largeViews.set(key,{dx:0,dy:0,factor:1,fold:base.fold});
 return largeViews.get(key)
}
function viewportHTML(){
 return '<div class="mapCard"><div class="work-map'+(expanded?' whole':'')+'"><div class="map-board"><div class="guide-marks" aria-hidden="true"></div>'+
 '<div class="map-viewport" tabindex="0" role="region" aria-label="制作思路树，拖动画布平移，按住 Ctrl 滚动缩放"><div id="workspaceTree"></div></div>'+
 '<div class="map-tools" role="group" aria-label="画布操作">'+
 '<button data-map="minus" aria-label="缩小" title="缩小">'+mapIcon('M5 12h14')+'</button><button data-map="reset" title="恢复原始大小" id="mapPercent">100%</button><button data-map="plus" title="放大" aria-label="放大">'+icon('plus',16)+'</button><i></i>'+
 '<button data-map="fit" title="适应画布" aria-label="适应画布">'+mapIcon('M4 9V4h5m6 0h5v5m0 6v5h-5m-6 0H4v-5M9 9h6v6H9z')+'</button></div>'+
 '<div class="map-hint">拖动平移　 Ctrl + 滚轮缩放</div>'+
 '<button class="notesJump" type="button" aria-controls="branchSheet" aria-expanded="false" title="展开或收起当前分支记录"><span>'+esc(selected().name)+'</span><i></i><b>分支记录</b>'+icon('next',14)+'</button></div></div></div>'+filmDesk.strip()
}
function leafHas(n){
 const b=current(),p=project();
 return !!(p?.facts[n]||p?.decisions[n]||b.notes[n]?.trim()||b.pins[n]?.length)
}
function nodeUI(jm,el,node){
 const {s,leaf}=node.data;
 if(node.isroot){
  el.classList.add('mm-main');
  el.innerHTML='<button type="button" data-map="fit" class="trunk" title="'+esc(node.topic)+' · 适应画布" aria-label="居中显示整张思路树">'+spool+'<span>'+esc(node.topic)+'</span></button>';
  return true
 }
 const [edge,bg,fg]=palette[s];
 el.style.setProperty('--edge-ink',edge);el.style.setProperty('--wash',bg);el.style.setProperty('--branch-ink',fg);
 el.classList.add(s<3?'mm-left':'mm-right');
 if(leaf!=null){
  el.classList.add('mm-leaf');
  el.innerHTML='<button class="twig" data-step="'+s+'" data-leaf="'+esc(leaf)+'" title="'+esc(node.topic)+'"><span>'+esc(node.topic)+'</span><i aria-hidden="true"></i></button>'
 }else{
  el.classList.add('mm-stage');
  el.innerHTML='<button class="tree-phase" data-step="'+s+'"><em>0'+(s+1)+'</em><span>'+esc(node.topic)+'</span></button>'
 }
 return true
}
function updateMapMark(){
 const b=current(),l=selected(),board=$('.map-board');if(!board)return;
 const name=document.querySelector('.notesJump span');if(name)name.textContent=l.name;
 const countTag=document.querySelector('.notesJump i');
 if(countTag){const num=b.pins[l.id]?.length||0;countTag.textContent=num?num+' 项':''}
 for(const btn of board.querySelectorAll('[data-step]')){
  const d=btn.dataset,isLeaf=d.leaf!=null,isOn=isLeaf?d.leaf===l.id:+d.step===b.step;
  btn.classList.toggle('on',isOn);btn.setAttribute('aria-pressed',String(isOn));
  if(isLeaf){
   const filled=leafHas(d.leaf);
   btn.classList.toggle('marked',filled);
   const count=b.pins[d.leaf]?.length||0;
   btn.querySelector('i').textContent=count?String(count):'';
   btn.removeAttribute('title');btn.setAttribute('aria-label',btn.querySelector('span').textContent+(count?' · 已关联 '+count+' 项':filled?' · 已有记录':''))
  }
 }
 const keys=leafIds(),count=keys.filter(leafHas).length;
 const status=$('#mapCount');if(status)status.textContent=count?'有记录的分支 '+count+' / '+keys.length:keys.length+' 个分支'
}
function leafIds(){return steps.flatMap((_,s)=>leaves(s).map(x=>x.id))}
function paint(){
 const obj=activeMap;if(!obj?.el.isConnected)return;
 const {el,port,model}=obj;
 const w=port.clientWidth,h=port.clientHeight-38;
 const width=model.view.size.w,height=model.view.size.h;
 if(!width||!height||w<1||h<1)return;
 const normal=Math.min((w-16)/width,(h-9)/height);
 const fit=Math.min(expanded?1.86:1.42,normal);
 const scale=Math.max(.18,Math.min(2.8,fit*view.factor));
 obj.fit=fit;obj.scale=scale;
 view.dx=Math.max(-width*scale*.5-w*.31,Math.min(width*scale*.5+w*.31,view.dx));
 view.dy=Math.max(-height*scale*.5-h*.31,Math.min(height*scale*.5+h*.31,view.dy));
 el.style.transform='translate('+(w/2-width*scale/2+view.dx)+'px,'+(h/2-height*scale/2+view.dy+4)+'px) scale('+scale+')';
 $('#mapPercent').textContent=Math.round(scale*100)+'%';
}
// 只改连线的水平间距。按本机 jsMind 的实际宽高计算左右各两段延伸量。
function spreadBranches(){
 const obj=activeMap;
 if(!obj?.el.isConnected)return;
 const {port,model}=obj,{layout,view:canvas}=model;
 const w=port.clientWidth,h=port.clientHeight-47;
 if(w<=60||h<=0||!canvas.size.h||!canvas.size.w)return;
 const fitY=Math.min(expanded?1.86:1.42,h/canvas.size.h);
 const margin=Math.max(24,Math.min(108,w*.029));
 const old=layout.opts.hspace;
 const target=Math.round(old+((w-2*margin)/fitY-canvas.size.w)/4);
 const spacing=Math.max(34,Math.min(920,target));
 if(old===spacing)return;
 layout.opts.hspace=spacing;
 layout.cache_valid=false;
 layout.layout_offset();
 canvas.relayout();
 return true
}
const widthBand=()=>innerWidth<=1170?0:innerWidth<=1190?1:2;
let narrow=null;
const ro=new ResizeObserver(()=>{
 if(!activeMap?.el.isConnected)return;
 if(expanded){
  const root=$('#thoughtMap'),heading=root?.querySelector('.tree-heading');
  if(heading)root.style.setProperty('--mapToolsH',Math.ceil(heading.getBoundingClientRect().height)+'px')
 }
 if(narrow!==widthBand()){
  const el=activeMap.port;
  el.replaceWith(el.cloneNode(false));$('.map-viewport').innerHTML='<div id="workspaceTree"></div>';draw()
 }else{
  const changed=spreadBranches();
  if(changed)activeMap.configure();
  paint();
  if(changed)illuminate()
 }
});
function showSelection(){
 const v=$('.map-viewport'),btn=$('.twig.on');if(!v||!btn||!btn.getClientRects().length)return;
 const r=v.getBoundingClientRect(),a=btn.getBoundingClientRect();
 view.dx+=Math.max(0,r.left+10-a.left)-Math.max(0,a.right-r.right+10);
 view.dy+=Math.max(0,r.top+10-a.top)-Math.max(0,a.bottom-r.bottom+43);
 paint()
}
function zoomTo(scale,point){
 if(!activeMap)return;
 const {port,fit,scale:old}=activeMap,r=port.getBoundingClientRect();
 const val=Math.max(Math.min(fit,.45),Math.min(2.8,scale));
 const x=point?point.clientX-r.left-r.width/2:0,y=point?point.clientY-r.top-(r.height-38)/2-4:0;
 view.dx=x-(x-view.dx)*val/old;view.dy=y-(y-view.dy)*val/old;view.factor=val/fit;paint()
}
// JS Mind 折叠后会立即隐藏子节点。只把本次消失的线和标签保留在不接收操作的图层中。
function foldEcho(step){
 const {el}=activeMap,stem=el.querySelector('jmexpander[nodeid="stage'+step+'"]');
 if(!stem)return null;
 const x=parseFloat(stem.style.left)+7,y=parseFloat(stem.style.top)+7;
 const labels=Array.from(el.querySelectorAll('.twig[data-step="'+step+'"]')).map(b=>{
  const n=b.closest('jmnode'),echo=document.createElement('div'),tag=b.cloneNode(true);
  echo.className='foldEcho '+(step<3?'mm-left':'mm-right');echo.inert=true;echo.setAttribute('aria-hidden','true');
  tag.removeAttribute('data-step');tag.removeAttribute('data-leaf');tag.tabIndex=-1;echo.append(tag);
  const left=parseFloat(n.style.left),top=parseFloat(n.style.top);
  echo.style.left=left+'px';echo.style.top=top+'px';
  return [echo,x-left-n.offsetWidth/2,y-top-n.offsetHeight/2]
 });
 const lines=pathList().filter(p=>p.dataset.s===String(step)&&p.dataset.level==='child').map(p=>p.cloneNode(true));
 return ()=>{
  if(!el.isConnected)return;
  const layer=document.createElementNS(SVG_NS,'g');layer.classList.add('foldEcho');layer.setAttribute('aria-hidden','true');
  el.querySelector('svg.jsmind').append(layer);
  for(const p of lines){
   p.removeAttribute('data-route-leaf');p.removeAttribute('data-id');layer.append(p);
   p.animate([{strokeDasharray:'100 100',strokeDashoffset:0,opacity:1},{strokeDasharray:'100 100',strokeDashoffset:100,opacity:0}],{duration:335,easing:'cubic-bezier(.38,.05,.4,1)'})
  }
  for(const [node,dx,dy] of labels){
   el.querySelector('jmnodes').append(node);
   const a=node.animate([{transform:'none',opacity:1},{offset:.65,opacity:.8},{transform:'translate('+dx+'px,'+dy+'px) scale(.48)',opacity:0}],{duration:330,easing:'cubic-bezier(.32,.02,.32,1)'});
   a.onfinish=a.oncancel=()=>node.remove()
  }
  const out=layer.animate([{opacity:1},{opacity:0}],{duration:345});
  out.onfinish=out.oncancel=()=>layer.remove()
 }
}
let framing=null,scaleMotion=null;
function frameMap(open){
 if(!activeMap?.el.isConnected||expanded===open)return;
 const {port,el}=activeMap,box=port.closest('.work-map'),holder=box.closest('#thoughtMap'),button=holder.querySelector('[data-tree=expand]');
 const from=box.getBoundingClientRect(),state=snapshotMap();
 framing?.cancel();scaleMotion?.cancel();
 expanded=open;editing='';
 largeViews.clear();
 view=getView();
 holder.scrollTop=0;
 box.classList.toggle('whole',open);
 holder.style.setProperty('--mapToolsH',Math.ceil(holder.querySelector('.tree-heading').getBoundingClientRect().height)+'px');
 button.setAttribute('aria-pressed',String(open));
 button.innerHTML=icon(open?'unfold':'fold',16)+(open?'退出大图':'放大画布');
 if(spreadBranches())activeMap.configure();
 paint();animateNodes(state);
 const end=box.getBoundingClientRect();
 const delta=from.top-end.top,scale=from.height/Math.max(1,end.height);
 box.style.transformOrigin='50% 0';
 framing=box.animate([{transform:'translateY('+delta+'px) scaleY('+scale+')',opacity:.93},{transform:'none',opacity:1}],{duration:425,easing:'cubic-bezier(.28,.06,.23,1)'});
 if(!open&&end.top<0)holder.scrollIntoView({block:'start',behavior:'instant'});
 if(open)holder.scrollTop=0;
}
function unfoldStage(i){
 const button=activeMap?.el.querySelector('jmexpander[nodeid="stage'+i+'"][aria-expanded=false]');
 if(button){getView().fold.add(i);button.click()}
}


function mapCommand(cmd){
 if(!activeMap)return;
 const el=activeMap.el,from=getComputedStyle(el).transform;
 scaleMotion?.cancel();

 if(cmd==='fit'){view.dx=view.dy=0;view.factor=1;paint()}
 else if(cmd==='reset'){view.dx=view.dy=0;zoomTo(1)}
 else zoomTo(activeMap.scale*(cmd==='plus'?1.2:1/1.2))
 if(from!=='none')scaleMotion=el.animate([{transform:from},{transform:el.style.transform}],{duration:270,easing:'cubic-bezier(.26,.05,.25,1)'})
}
function lineUI({ctx,start_point:a,end_point:b}){
 // jsMind supplies endpoints from child back to parent.
 const large=palette.some(c=>c[0]===ctx.getAttribute('stroke'));
 const gap=a.x-b.x;
 const d=large?'M '+b.x+' '+b.y+' C '+(b.x+gap*.71)+' '+b.y+' '+(b.x+gap*.52)+' '+a.y+' '+a.x+' '+a.y:
 'M '+b.x+' '+b.y+' C '+(b.x+gap*.50)+' '+b.y+' '+(b.x+gap*.22)+' '+a.y+' '+a.x+' '+a.y;
 ctx.setAttribute('d',d);ctx.setAttribute('stroke-width',large?'2.4':'1.45');ctx.setAttribute('stroke-linecap','round');
 ctx.setAttribute('fill','none')
}

function draw(){
 const el=$('#workspaceTree'),port=$('.map-viewport'),b=current();if(!el)return;
 ro.disconnect();view=getView();narrow=widthBand();
 const children=steps.map((v,s)=>({id:'stage'+s,topic:v[1],s,direction:s<3?'left':'right',expanded:!view.fold.has(s),'leading-line-color':palette[s][0],
 children:leaves(s).map((n,i)=>({id:'leaf'+s+'_'+i,topic:n.name,leaf:n.id,s,'leading-line-color':palette[s][0]+'ac'}))}));
 const data={meta:{name:'视频制作思路',author:'本地工作台',version:'1'},format:'node_tree',data:{id:'topic',topic:bookName(b),children}};
 const model=new jsMind({container:'workspaceTree',mode:'full',editable:false,support_html:false,log_level:'warn',
   layout:{hspace:innerWidth<=1170?61:Math.min(128,Math.floor(innerWidth*.076)),vspace:5,pspace:16,cousin_space:18},
   view:{engine:'svg',hmargin:0,vmargin:2,draggable:false,custom_node_render:nodeUI,custom_line_render:lineUI},
   shortcut:{enable:false},default_event_handle:{enable_mousedown_handle:false,enable_click_handle:false,enable_dblclick_handle:false,enable_mousewheel_handle:false}});
 model.show(data,true);
 activeMap={el,port,model};
 // The view transform handles panning. Native jsMind still owns the layout and the node open state.
 const configure=()=>{for(const ex of el.querySelectorAll('jmexpander[nodeid^="stage"]')){
   const s=Number(ex.getAttribute('nodeid').slice(5)),open=!view.fold.has(s);
   ex.setAttribute('role','button');ex.tabIndex=0;ex.title=(open?'收起':'展开')+steps[s][1];
   ex.setAttribute('aria-label',ex.title);ex.setAttribute('aria-expanded',String(open));ex.style.setProperty('--edge-ink',palette[s][0]);
   ex.textContent=open?'−':'+';
  }};
 const toggle=ex=>{
   const snapshot=moving?snapshotMap():null;
   const id=ex.getAttribute('nodeid'),s=Number(id.slice(5));
   el.querySelectorAll('.foldEcho').forEach(n=>n.remove());
   const leaving=!view.fold.has(s)?foldEcho(s):null;
   if(view.fold.has(s))view.fold.delete(s);else view.fold.add(s);
   model.toggle_node(id);spreadBranches();configure();paint();animateNodes(snapshot);leaving?.()
 };
 activeMap.configure=configure;spreadBranches();configure();paint();ro.observe(port);updateMapMark();followBranch(port);filmDesk.reel(el.querySelector('.reel'));
 if(lastMapBook!==b.id||performance.now()-openingAt<180){
  if(lastMapBook!==b.id)openingAt=performance.now();
  animateNodes(null);lastMapBook=b.id
 }else illuminate();
 port.onclick=e=>{const ex=e.target.closest('jmexpander');if(ex){e.stopPropagation();toggle(ex)}};
 port.onkeydown=e=>{
   if(e.target.matches('jmexpander')&&(e.key==='Enter'||e.key===' ')){e.preventDefault();toggle(e.target);return}
   if(e.key==='+'||e.key==='='||e.key==='-'||e.key==='0'){e.preventDefault();mapCommand(e.key==='-'?'minus':e.key==='0'?'fit':'plus')}
 };
 port.addEventListener('wheel',e=>{if(e.ctrlKey||e.metaKey){e.preventDefault();scaleMotion?.cancel();zoomTo(activeMap.scale*Math.exp(-e.deltaY*.0025),e)}},{passive:false});
 let start=null;
 port.onpointerdown=e=>{
  if(e.button!==0||e.target.closest('button,jmexpander'))return;
  scaleMotion?.cancel();start=[e.clientX-view.dx,e.clientY-view.dy];port.setPointerCapture(e.pointerId);port.classList.add('moving')
 };
 port.onpointermove=e=>{if(start){view.dx=e.clientX-start[0];view.dy=e.clientY-start[1];paint()}};
 port.onpointerup=port.onlostpointercapture=port.onpointercancel=()=>{start=null;port.classList.remove('moving')};
 port.ondblclick=e=>{if(!e.target.closest('button,jmexpander'))mapCommand('fit')};
 port.onfocusin=e=>{if(e.target.matches('button:focus-visible')){const rect=e.target.getBoundingClientRect(),box=port.getBoundingClientRect();if(rect.left<box.left||rect.top<box.top||rect.bottom>box.bottom-40||rect.right>box.right){view.dx+=box.left+box.width/2-rect.left-rect.width/2;view.dy+=box.top+box.height/2-rect.top-rect.height/2;paint()}}};
}
function bind(){
 draw();bindEditor();pinBoard.paintPins()
}
function bindEditor(){

 const b=current(),item=selected();
 $('#bookSelect').onchange=e=>{data.current=e.target.value;editing='';persist();render()};
 const f=$('#treeForm');if(!f)return;
 f.onsubmit=e=>{e.preventDefault();const title=$('#treeName').value.trim();if(!title){$('#treeName').focus();return}

 if(editing==='add'){const n={id:uid(),step:b.step,name:title};b.extra.push(n);b.leaf=n.id}
 if(editing==='editLeaf')b.extra.find(n=>n.id===item.id).name=title;
 const action=editing;editing='';persist();
 const old=action==='add'&&moving?snapshotMap():null;
 refresh();
 if(old)animateNodes(old);
 if(action==='add'||action==='editLeaf')showSelection()};
}
function refresh(focus=''){
 const map=$('#thoughtMap');if(!map)return;
 detach();
 map.innerHTML=treeHTML();bind();filmDesk.spin();

 if(editing){$('#treeName').focus();$('#treeName').select();$('#treeName').scrollIntoView({block:'nearest'})}
 else if(focus)$(focus)?.focus({preventScroll:true})
}
function exportNotes(){
 const b=current(),title=bookName(b),rows=['# '+title,'',project()?'项目 '+project().id.slice(4)+'　'+project().status+'　下一步 '+project().next:'选题草稿 · 关联条目供挑选，不代表已经使用或通过验收。'];
 for(let i=0;i<steps.length;i++){rows.push('','## '+(i+1)+'　'+steps[i][1]);for(const n of leaves(i)){
 rows.push('','### '+n.name,n.tip,'',project()?.facts[n.id]||'',project()?.decisions[n.id]||'',b.notes[n.id]||'');
 if(n.refs.length)rows.push('参阅　'+n.refs.map(textKey).filter(Boolean).join('、'));
 for(const x of (b.pins[n.id]||[]).map(pinItem).filter(Boolean))rows.push((ReelDrop.valid(x,n.id)?'- 正文指定　':'- 旧关联待核　')+display(x.g)+' / '+x.id+' / '+x.t+'　'+x.s)
 }}
 FrameDesk.exportNotes(title,rows.join('\r\n'))
}
function pinControl(x){
 if(!x||x.memory||x.g==='制作要求')return '';
 if(readOnly())return '<div class="pin-control"><span>只读归档 · '+esc(bookName(current()))+'</span></div>';
 const b=current(),n=selected(),yes=(b.pins[n.id]||[]).includes(x.uid);
 if(!yes&&!ReelDrop.valid(x,n.id)){
  if(!ReelDrop.keys(x).length)return '';
  return '<div class="pin-control"><span>'+esc(ReelDrop.reason(x,n.id))+'<small>前 5 秒由 AI 独立选材</small></span><button class="link" data-go="工作台">思路树 '+icon('arr',15)+'</button></div>'
 }
 const other=steps.flatMap((s,i)=>leaves(i).filter(l=>l.id!==n.id&&(b.pins[l.id]||[]).includes(x.uid)).map(l=>l.name));
 return '<div class="pin-control"><span>正文指定　'+esc(bookName(b))+' / '+esc(n.name)+(other.length?'<small>已关联到 '+esc(other.join('、'))+'</small>':'')+'</span><button class="ghost" data-linkitem="'+x.i+'" aria-pressed="'+yes+'">'+icon(yes?'close':'plus',15)+(yes?'取消关联':'指定给正文')+'</button><button class="link" data-go="工作台">思路树 '+icon('arr',15)+'</button></div>'
}
function click(d,button){
 const b=current();
 if('map'in d){mapCommand(d.map);return true}
 if('step' in d){
  const next=+d.step;
  b.leaf=d.leaf||(next===b.step?b.leaf:leaves(next)[0].id);b.step=next;editing='';persist();
  if(view.fold.has(next)){
   unfoldStage(next);updateMapMark();showSelection()
  }
  else if($('#treeForm'))refresh();
  else{
   updateMapMark();illuminate();
   if(!d.leaf)showSelection()
  }
  if(pinBoard.visible())pinBoard.follow();return true
 }
 if('tree' in d){
  if(readOnly()&&['remove','dropDraft','add','editLeaf'].includes(d.tree))return true;
  if(d.tree==='remove'||d.tree==='dropDraft'){
   if(editing==='editLeaf'&&selected().custom){
    const n=selected();
    if(!confirm('删除分支「'+n.name+'」及它的笔记和关联？素材原件会保留。'))return true;
    b.extra=b.extra.filter(x=>x.id!==n.id);delete b.notes[n.id];delete b.pins[n.id];b.leaf=leaves(b.step)[0].id
   }else if(d.tree==='dropDraft'&&!editing&&!b.id.startsWith('job-')){
    if(!confirm('删除「'+(bookName(b))+'」的全部草稿、笔记和关联？如需备份，请先取消并导出笔记。素材原件会保留。'))return true;
    data.books=data.books.filter(x=>x!==b);
    if(!data.books.length)data.books.push({id:uid(),name:'',notes:{},pins:{},extra:[],step:0,leaf:'0-0'});
    let target=data.books.find(v=>!readOnly(v.id)&&!v.id.startsWith('job-')&&!v.name&&!v.extra.length&&!Object.values(v.notes).some(Boolean)&&!Object.values(v.pins).some(a=>a.length));
    if(!target){target=emptyDraft();data.books.push(target)}
    data.current=target.id
   }else return true;
   editing='';persist();render();return true
  }
  if(d.tree==='export'){exportNotes();return true}
  if(!['add','editLeaf','cancel','expand'].includes(d.tree))return true;
  if(d.tree==='add')view.fold.delete(b.step);
  if(d.tree==='expand'){frameMap(!expanded);return true}else editing=d.tree==='cancel'?'':d.tree;
  refresh();
  return true
 }
 if('detach' in d||'linkitem'in d){
   if(readOnly())return true;
   const id=selected().id,x=all[+(d.detach??d.linkitem)],a=b.pins[id]||[];
   if(!a.includes(x.uid)&&(!('linkitem' in d)||!ReelDrop.valid(x,id)))return true;
   b.pins[id]=a.includes(x.uid)?a.filter(t=>t!==x.uid):[...a,x.uid];persist();
   if(d.linkitem!=null){const control=button.closest('.pin-control');control.outerHTML=pinControl(x);if(!saveOK)$('#inside .pin-control span').textContent='此浏览器无法保存，请导出笔记'}
   pinBoard.refresh();return true
 }
 return false
}
function detach(){if(pinBoard.visible())pinBoard.close();else pinBoard.stop();visibility.disconnect();ro.disconnect();activeMap=null}
function cancel(){if(editing){editing='';refresh();return true}if(expanded&&activeMap?.el.isConnected){frameMap(false);return true}return false}
// 画布、胶片、四库侧栏都在当前选题的同一组 pins 上操作。按用途保存正文指定。
function libraryMaterial(x){return !!x&&!x.memory&&isActive(x)&&(x.userFile||groups.includes(x.g))&&!!x.uid}
function branchView(){
 const b=current();
 return {id:b.id,name:bookName(b),locked:readOnly(),selected:selected().id,editing:!!editing,status:statusText(),
 books:data.books.map(item=>[item.id,dirLabel(item)]),
 nodes:steps.map((phase,step)=>({step,title:phase[1],children:leaves(step).map(l=>({key:l.id,label:l.name,custom:!!l.custom,pins:b.pins[l.id]||[]}))}))}
}
function showBranch(step,key){
 const b=current(),node=leaves(step).find(v=>v.id===key);
 if(!node||editing)return false;
 b.leaf=key;b.step=step;
 const v=getView();v.fold.delete(step);
 persist();return true
}
function chooseBook(id){
 if(editing||!data.books.some(b=>b.id===id))return false;
 data.current=id;persist();return true
}
function changePin(entry,index,remove=false,expected=null){
 const book=current(),step=entry.step,key=entry.key,x=all[index];
 if(readOnly())return {error:'已归档，仅供查看。已保留原有选材。'};
 if(!libraryMaterial(x)||editing||entry.book!==book.id||!Number.isInteger(step)||!steps[step])return null;
 const node=leaves(step).find(v=>v.id===key);
 if(!node)return null;
 if(!remove&&!ReelDrop.valid(x,key))return {error:ReelDrop.reason(x,key)};
 const old=book.pins[key]||[],exists=old.includes(x.uid),changed=remove?exists:!exists;
 if(expected&&!same(old,expected))return {error:'分支已更新，保留最新选材'};
 if(changed)book.pins[key]=remove?old.filter(t=>t!==x.uid):[...old,x.uid];
 const viewNow=getView(),unfold=!remove&&viewNow.fold.has(step);
 if(!remove){book.step=step;book.leaf=key;viewNow.fold.delete(step)}
 persist();
 if(active===home){
  if(unfold){unfoldStage(step);updateMapMark();pinBoard.paintPins()}
  else if(activeMap?.el.isConnected){
   updateMapMark();illuminate();pinBoard.paintPins();
  }else if(tab===3&&changed)pinBoard.paintPins()
 }
 return {changed,remove,label:node.name,count:book.pins[key]?.length||0,expected:[...(book.pins[key]||[])]}
}
function linkFromStrip(button,index){
 if(!button?.isConnected||!activeMap?.el.contains(button))return;
 const entry={book:current().id,step:Number(button.dataset.step),key:button.dataset.leaf};
 const result=changePin(entry,index);
 if(result)workShelf.feedback(entry,index,result)
}


// 保持原有 pins 数组格式。移动前按书、分支、素材三者核对，合并到一次持久写入。
function orderedKeys(){return steps.flatMap((_,i)=>leaves(i).map(n=>n.id))}
function locateLeaf(key){
 for(let i=0;i<steps.length;i++){const item=leaves(i).find(l=>l.id===key);if(item)return {step:i,item}}
}
function transfer({book,from,uid,to,anchor,after=false,remove=false}){
 const b=current(),src=locateLeaf(from),dest=remove?src:locateLeaf(to);
 if(readOnly())return {error:'此版本只读，已保留原有选材'};
 if(b.id!==book||editing||!src||!dest)return {error:'当前选题或分支已改变，请重新选择'};
 const origin=b.pins[from]||[],index=origin.indexOf(uid);
 if(index<0)return {error:'该素材已经移出原分支'};
 if(!remove&&!ReelDrop.valid(pinItem(uid),to))return {error:ReelDrop.reason(pinItem(uid),to)};
 if(!remove&&to===from&&uid===anchor)return null;
 if(!remove&&from!==to&&(b.pins[to]||[]).includes(uid))return {error:'目标分支已有这张卡片，原位置已保留'};
 const keys=remove||from===to?[from]:[from,to];
 const before=keys.map(k=>[k,(b.pins[k]||[]).slice()]);
 const remaining=origin.slice();remaining.splice(index,1);
 const updated={...b.pins,[from]:remaining};
 if(!remove){
  const entries=(updated[to]||[]).slice();
  const match=anchor==null?entries.length:entries.indexOf(anchor);
  if(match<0)return {error:'目标位置已变化，请重新拖动'};
  entries.splice(match+Number(after),0,uid);
  if(from===to&&entries.every((v,i)=>v===origin[i]))return null;
  updated[to]=entries
 }
 const focus=[b.step,b.leaf];
 const result=remove?'已取消关联':from===to?'顺序已调整':'已移到「'+dest.item.name+'」';
 const post=keys.map(k=>[k,updated[k].slice()]);
 b.pins=updated;
 if(!remove){b.leaf=to;b.step=dest.step;getView().fold.delete(dest.step)}
 persist();
 return {text:result,undo(){
   const now=current();
   if(readOnly()||now.id!==book||editing||post.some(([k,values])=>!locateLeaf(k)||JSON.stringify(now.pins[k])!==JSON.stringify(values)))return false;
    const pins={...now.pins};
    for(const [k,values] of before){
     if(values.some(uid=>!(pins[k]||[]).includes(uid)&&!ReelDrop.valid(pinItem(uid),k)))return false;
     pins[k]=values
    }
   now.pins=pins;
   if(locateLeaf(focus[1]))[now.step,now.leaf]=focus;
   persist();return true
 }}
}
function drawSelection(){
 if(activeMap?.el.isConnected){
  unfoldStage(current().step);
  updateMapMark();illuminate()
 }
}
function drawNote(){
 const area=document.querySelector('#noteBody');if(!area)return;
 area.innerHTML=inspector();bindNote()
}
function bindNote(){
 const note=document.getElementById('treeNote'),b=current(),item=selected();
 if(!note)return;
 if(readOnly()){
  note.readOnly=true;note.placeholder='本分支没有补充笔记';
  document.querySelector('#noteBody .noteManage')?.remove();return
 }
 note.oninput=()=>{
  const target=data.books.find(t=>t.id===b.id);
  if(readOnly()||!target||target!==current()){note.select();return}
  target.notes[item.id]=note.value;persist();updateMapMark()
 }
}


return {finish,reindex(){available=null},dropStatus,transfer,drawNote,drawSelection,pinItem,changePin,showBranch,chooseBook,branchView,libraryMaterial,linkFromStrip,candidates,approvedCount,treeHTML,bind,click,cancel,pinControl,steps,reset:()=>{editing='';expanded=false;largeViews.clear();lastMapBook=''},detach}
})();

