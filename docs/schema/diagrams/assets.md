# Assets Diagram

<svg viewBox="0 0 1280 760" role="img" aria-labelledby="assets-erd-title assets-erd-desc" xmlns="http://www.w3.org/2000/svg">
  <title id="assets-erd-title">Assets entity relationship diagram</title>
  <desc id="assets-erd-desc">Asset tables shown as table boxes with PK and FK rows. Relationship lines connect foreign key rows to referenced primary key rows.</desc>
  <style>
    .table { fill: #f8fafc; stroke: #1f2937; stroke-width: 1.5; }
    .header { fill: #8b8cf6; }
    .header-text { fill: #111827; font: 700 14px system-ui, sans-serif; }
    .cell { fill: #ffffff; stroke: #d1d5db; stroke-width: 1; }
    .cell-alt { fill: #eef2f7; stroke: #d1d5db; stroke-width: 1; }
    .key { font: 700 13px system-ui, sans-serif; fill: #111827; }
    .attr { font: 13px system-ui, sans-serif; fill: #111827; }
    .rel { fill: none; stroke: #6b7280; stroke-width: 1.5; }
  </style>

  <defs>
    <marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
      <path d="M 0 0 L 8 4 L 0 8 z" fill="#6b7280" />
    </marker>
  </defs>

  <!-- Asset Types -->
  <g id="asset-types">
    <rect class="table" x="40" y="30" width="230" height="86" rx="6" />
    <rect class="header" x="40" y="30" width="230" height="26" rx="6" />
    <text class="header-text" x="155" y="48" text-anchor="middle">asset_types</text>
    <rect class="cell" x="40" y="56" width="48" height="30" />
    <rect class="cell" x="88" y="56" width="182" height="30" />
    <text class="key" x="64" y="76" text-anchor="middle">PK</text>
    <text class="attr" x="98" y="76">id</text>
    <rect class="cell-alt" x="40" y="86" width="48" height="30" />
    <rect class="cell-alt" x="88" y="86" width="182" height="30" />
    <text class="key" x="64" y="106" text-anchor="middle">FK</text>
    <text class="attr" x="98" y="106">tenant_id</text>
  </g>

  <!-- Manufacturers -->
  <g id="manufacturers">
    <rect class="table" x="40" y="170" width="230" height="86" rx="6" />
    <rect class="header" x="40" y="170" width="230" height="26" rx="6" />
    <text class="header-text" x="155" y="188" text-anchor="middle">manufacturers</text>
    <rect class="cell" x="40" y="196" width="48" height="30" />
    <rect class="cell" x="88" y="196" width="182" height="30" />
    <text class="key" x="64" y="216" text-anchor="middle">PK</text>
    <text class="attr" x="98" y="216">id</text>
    <rect class="cell-alt" x="40" y="226" width="48" height="30" />
    <rect class="cell-alt" x="88" y="226" width="182" height="30" />
    <text class="key" x="64" y="246" text-anchor="middle">FK</text>
    <text class="attr" x="98" y="246">tenant_id</text>
  </g>

  <!-- Asset Models -->
  <g id="asset-models">
    <rect class="table" x="390" y="70" width="250" height="146" rx="6" />
    <rect class="header" x="390" y="70" width="250" height="26" rx="6" />
    <text class="header-text" x="515" y="88" text-anchor="middle">asset_models</text>
    <rect class="cell" x="390" y="96" width="48" height="30" />
    <rect class="cell" x="438" y="96" width="202" height="30" />
    <text class="key" x="414" y="116" text-anchor="middle">PK</text>
    <text class="attr" x="448" y="116">id</text>
    <rect class="cell-alt" x="390" y="126" width="48" height="30" />
    <rect class="cell-alt" x="438" y="126" width="202" height="30" />
    <text class="key" x="414" y="146" text-anchor="middle">FK</text>
    <text class="attr" x="448" y="146">tenant_id</text>
    <rect class="cell" x="390" y="156" width="48" height="30" />
    <rect class="cell" x="438" y="156" width="202" height="30" />
    <text class="key" x="414" y="176" text-anchor="middle">FK</text>
    <text class="attr" x="448" y="176">manufacturer_id</text>
    <rect class="cell-alt" x="390" y="186" width="48" height="30" />
    <rect class="cell-alt" x="438" y="186" width="202" height="30" />
    <text class="key" x="414" y="206" text-anchor="middle">FK</text>
    <text class="attr" x="448" y="206">asset_type_id</text>
  </g>

  <!-- Asset Statuses -->
  <g id="asset-statuses">
    <rect class="table" x="750" y="30" width="230" height="86" rx="6" />
    <rect class="header" x="750" y="30" width="230" height="26" rx="6" />
    <text class="header-text" x="865" y="48" text-anchor="middle">asset_statuses</text>
    <rect class="cell" x="750" y="56" width="48" height="30" />
    <rect class="cell" x="798" y="56" width="182" height="30" />
    <text class="key" x="774" y="76" text-anchor="middle">PK</text>
    <text class="attr" x="808" y="76">id</text>
    <rect class="cell-alt" x="750" y="86" width="48" height="30" />
    <rect class="cell-alt" x="798" y="86" width="182" height="30" />
    <text class="key" x="774" y="106" text-anchor="middle">FK</text>
    <text class="attr" x="808" y="106">tenant_id</text>
  </g>

  <!-- Assets -->
  <g id="assets">
    <rect class="table" x="750" y="180" width="230" height="146" rx="6" />
    <rect class="header" x="750" y="180" width="230" height="26" rx="6" />
    <text class="header-text" x="865" y="198" text-anchor="middle">assets</text>
    <rect class="cell" x="750" y="206" width="48" height="30" />
    <rect class="cell" x="798" y="206" width="182" height="30" />
    <text class="key" x="774" y="226" text-anchor="middle">PK</text>
    <text class="attr" x="808" y="226">id</text>
    <rect class="cell-alt" x="750" y="236" width="48" height="30" />
    <rect class="cell-alt" x="798" y="236" width="182" height="30" />
    <text class="key" x="774" y="256" text-anchor="middle">FK</text>
    <text class="attr" x="808" y="256">tenant_id</text>
    <rect class="cell" x="750" y="266" width="48" height="30" />
    <rect class="cell" x="798" y="266" width="182" height="30" />
    <text class="key" x="774" y="286" text-anchor="middle">FK</text>
    <text class="attr" x="808" y="286">model_id</text>
    <rect class="cell-alt" x="750" y="296" width="48" height="30" />
    <rect class="cell-alt" x="798" y="296" width="182" height="30" />
    <text class="key" x="774" y="316" text-anchor="middle">FK</text>
    <text class="attr" x="808" y="316">status_id</text>
  </g>

  <!-- Asset Assignments -->
  <g id="asset-assignments">
    <rect class="table" x="390" y="390" width="250" height="176" rx="6" />
    <rect class="header" x="390" y="390" width="250" height="26" rx="6" />
    <text class="header-text" x="515" y="408" text-anchor="middle">asset_assignments</text>
    <rect class="cell" x="390" y="416" width="48" height="30" />
    <rect class="cell" x="438" y="416" width="202" height="30" />
    <text class="key" x="414" y="436" text-anchor="middle">PK</text>
    <text class="attr" x="448" y="436">id</text>
    <rect class="cell-alt" x="390" y="446" width="48" height="30" />
    <rect class="cell-alt" x="438" y="446" width="202" height="30" />
    <text class="key" x="414" y="466" text-anchor="middle">FK</text>
    <text class="attr" x="448" y="466">tenant_id</text>
    <rect class="cell" x="390" y="476" width="48" height="30" />
    <rect class="cell" x="438" y="476" width="202" height="30" />
    <text class="key" x="414" y="496" text-anchor="middle">FK</text>
    <text class="attr" x="448" y="496">asset_id</text>
    <rect class="cell-alt" x="390" y="506" width="48" height="30" />
    <rect class="cell-alt" x="438" y="506" width="202" height="30" />
    <text class="key" x="414" y="526" text-anchor="middle">FK</text>
    <text class="attr" x="448" y="526">person_id</text>
    <rect class="cell" x="390" y="536" width="48" height="30" />
    <rect class="cell" x="438" y="536" width="202" height="30" />
    <text class="key" x="414" y="556" text-anchor="middle">FK</text>
    <text class="attr" x="448" y="556">location_id</text>
  </g>

  <!-- Asset Circulations -->
  <g id="asset-circulations">
    <rect class="table" x="750" y="390" width="250" height="176" rx="6" />
    <rect class="header" x="750" y="390" width="250" height="26" rx="6" />
    <text class="header-text" x="875" y="408" text-anchor="middle">asset_circulations</text>
    <rect class="cell" x="750" y="416" width="48" height="30" />
    <rect class="cell" x="798" y="416" width="202" height="30" />
    <text class="key" x="774" y="436" text-anchor="middle">PK</text>
    <text class="attr" x="808" y="436">id</text>
    <rect class="cell-alt" x="750" y="446" width="48" height="30" />
    <rect class="cell-alt" x="798" y="446" width="202" height="30" />
    <text class="key" x="774" y="466" text-anchor="middle">FK</text>
    <text class="attr" x="808" y="466">tenant_id</text>
    <rect class="cell" x="750" y="476" width="48" height="30" />
    <rect class="cell" x="798" y="476" width="202" height="30" />
    <text class="key" x="774" y="496" text-anchor="middle">FK</text>
    <text class="attr" x="808" y="496">asset_id</text>
    <rect class="cell-alt" x="750" y="506" width="48" height="30" />
    <rect class="cell-alt" x="798" y="506" width="202" height="30" />
    <text class="key" x="774" y="526" text-anchor="middle">FK</text>
    <text class="attr" x="808" y="526">person_id</text>
    <rect class="cell" x="750" y="536" width="48" height="30" />
    <rect class="cell" x="798" y="536" width="202" height="30" />
    <text class="key" x="774" y="556" text-anchor="middle">FK</text>
    <text class="attr" x="808" y="556">location_id</text>
  </g>

  <!-- External refs -->
  <g id="persons">
    <rect class="table" x="1060" y="390" width="180" height="56" rx="6" />
    <rect class="header" x="1060" y="390" width="180" height="26" rx="6" />
    <text class="header-text" x="1150" y="408" text-anchor="middle">persons</text>
    <rect class="cell" x="1060" y="416" width="48" height="30" />
    <rect class="cell" x="1108" y="416" width="132" height="30" />
    <text class="key" x="1084" y="436" text-anchor="middle">PK</text>
    <text class="attr" x="1118" y="436">id</text>
  </g>

  <g id="locations">
    <rect class="table" x="1060" y="510" width="180" height="56" rx="6" />
    <rect class="header" x="1060" y="510" width="180" height="26" rx="6" />
    <text class="header-text" x="1150" y="528" text-anchor="middle">locations</text>
    <rect class="cell" x="1060" y="536" width="48" height="30" />
    <rect class="cell" x="1108" y="536" width="132" height="30" />
    <text class="key" x="1084" y="556" text-anchor="middle">PK</text>
    <text class="attr" x="1118" y="556">id</text>
  </g>

  <path class="rel" d="M 390 206 H 270 V 71 H 88" />
  <path class="rel" d="M 390 176 H 270 V 211 H 88" />
  <path class="rel" d="M 750 286 H 640 V 111 H 438" />
  <path class="rel" d="M 750 316 H 690 V 71 H 798" />
  <path class="rel" d="M 640 496 H 700 V 221 H 798" />
  <path class="rel" d="M 750 496 H 700 V 221 H 798" />
  <path class="rel" d="M 640 526 H 1040 V 431 H 1108" />
  <path class="rel" d="M 1000 526 H 1040 V 431 H 1108" />
  <path class="rel" d="M 640 556 H 1030 V 551 H 1108" />
  <path class="rel" d="M 1000 556 H 1030 V 551 H 1108" />
</svg>
