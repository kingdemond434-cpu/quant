# carry_hold96.ps1 -- copies the 96 Audit exact-head HOLD verdicts, byte for byte, into the
# admin-only verdict drop. Source: C:\Users\Administrator\verdict_hold96 (staged by the RC session
# from GitHub claude/final-r25 @ 347a17f727, sha-verified). Writes nothing else. Never overwrites.
$ErrorActionPreference = 'Stop'
$src = 'C:\Users\Administrator\verdict_hold96'
$dst = 'C:\opt\bridge\quant\drop_local\verdicts'
$want = [ordered]@{
  'hold-pr100-8389227f1d-br.json' = '4c8b2821d6722c177cd740b7fb68728a8889cdd7369376fac9479b0675586814'
  'hold-pr101-29d442079c-br.json' = '5b349baedeb1084edee6fe7f055c417dbc283be644ddf8b3cd83001c30c00459'
  'hold-pr102-e922adbb3b-br.json' = 'd6869cafbb3970f47e15fd343a1185e4f623f870fcd03aa7a8b7bafe21981500'
  'hold-pr103-12e9c51e00-br.json' = '242d75b897ef469e4858341ee377a1ccdaf7396cec268983c056f9eb416ba230'
  'hold-pr104-bea7a84194-br.json' = '71b67bc61b0857167bd51dd63ed6857e6dc2f239ce9ab08da76aded30137277d'
  'hold-pr105-0b1b42d17b-br.json' = 'a611f515cfc72e463dd4fd2b719fb1723f0eaf085fee6be3fc62e56e4aa00267'
  'hold-pr106-bf82c8c09c-br.json' = '1f8c656c130851fa3da858f18f604763cc68d167cf19f7be70ed8223c6ca0a9b'
  'hold-pr107-4ff7f0abcc-br.json' = '83863e4bd3dc2967fe23dc1ed87a6e813f5a6a065d6d2fdab37e1ca0dc40c89e'
  'hold-pr108-056f8b8bb7-br.json' = 'd8bfdb0beec39caf4d4e4c572d8ee793c5f66de9b3a5af372c51b0693ea69b80'
  'hold-pr109-5eb34a525d-br.json' = '9b644b9c49ceab4f0435f203a3cd5b97d4c302e3af11891426f9e392832a9341'
  'hold-pr11-b06bbee0bb-br.json' = 'a63093c7a6716971e168d8f7a60feb66acfd43ab78117ece4938142672864cba'
  'hold-pr110-af13ed19b2-br.json' = 'd70a576064a0e742fad29801eb9e6300fdcf02546df9cb11fa8f0bf9a1445694'
  'hold-pr111-dde87f5341-br.json' = '41873271b13536b45a7e754cd54e315dd3ab0d403c6a820ef5aa38b3dc493b3d'
  'hold-pr112-b7c3067177-br.json' = 'bfb071f77fec7e20b71a6c0313dbea2f3fd826c4677a6e4dbdb401efe6b35587'
  'hold-pr113-7ff04af8c3-br.json' = '20589878edf329b7d395e9db0440b991afbd69dfdf25c8f3c7aab73905ff4454'
  'hold-pr114-0f08c2ba93-br.json' = 'b1739ed95dd8e04dd3100c9759d185d0cf354a0d034e1517909d3bb02fc607f2'
  'hold-pr115-5c9d2dfe25-br.json' = '7a4d34f9ddc82ec4ff7ddb1b98c4d0d39bc8862b34fd39e1ec92b5df2e9123ae'
  'hold-pr116-54add59d2b-br.json' = '1d32580d109cc5839c4b94487b9cf2accafecd11202a09b05f7dcb9bb8688c95'
  'hold-pr117-c17cd43f11-br.json' = '1fc572d1657fa72509342e38bae5b7d89e4eec56ab389fc28476ee563ca24f09'
  'hold-pr121-5c958999ca-br.json' = '7914f6f3580d2543ea80e467643f8656e65f312f673b3a91a8c2dfea047dc338'
  'hold-pr122-0f15f1f27d-br.json' = 'e5fba5341d3db043f8a185fe505809d390d038efd171cac676130744411fa0c5'
  'hold-pr123-3d1e4b7c76-br.json' = 'ac3367353276bf5b682e0329c232ec8606c63088a8f3957d3846fc11b8624e17'
  'hold-pr124-50ac4e27ab-br.json' = '88424f5b2566c1c57950f757a2e69964b52baca130b11d1d4ecd0fa3e843f36c'
  'hold-pr125-11092049f3-br.json' = 'dd40c33bbad36410e582baac2f8e1bcbcc89df184544ca9ed25a465d7c5735f2'
  'hold-pr126-796e9d0f15-br.json' = 'e9f4b18963a21afcbafd50b1bf30f8eebff16ab3482e605f1d0d2157705307b3'
  'hold-pr127-79af9260ed-br.json' = '756b320d4705a1d1fddfb098c0285e02b48e6d7cd289aeec912530712b0aee22'
  'hold-pr128-249c3f3a97-br.json' = '12079b253715d7e875d4d07fdbb57f67d88e7a66d4995c0f224d3f66d52bc674'
  'hold-pr129-e69ffaf5c4-br.json' = 'ddbd3add026d32870ecf9ae4896eed1df2e605e329136114c281151889965116'
  'hold-pr130-dfebc97913-br.json' = '6f3192640d76dc59ed4c4af6918aa2e4abcf3501f833ef9ba6e309f86b8a298c'
  'hold-pr131-112c8e435b-br.json' = 'c49cbc34dd5d791e883c65b614c6feb846219cff4161d43897cb7353ac9754ae'
  'hold-pr132-0b741c90d5-br.json' = 'cb9370bf0da4b26d5cc37a88c55813ce04e20a9ae0a7e6331ba08c544e4d188a'
  'hold-pr133-2bacf2888b-br.json' = '43c134117152cf819a6affa6b9e7552261329303561b185c48dd50056cdb33c5'
  'hold-pr134-78c75069f6-br.json' = '46110cacccc7230363b8a4adf4e44635fc96f085b8b5148c8dc41e6d634323d0'
  'hold-pr135-e5730d232b-br.json' = 'febc9aaacf4fe1be6c579a7b330d5e0fabe20e8e4f5938a1c6dbd14f683e90b6'
  'hold-pr136-a9575c8cb5-br.json' = 'dabb5afbf14ddedb023beb759c32856182db939c4e51825c907bc01dda288ab6'
  'hold-pr137-8f655ea958-br.json' = '76ca0a1065b0b34621428f13471455a8651460db839f29f2ecf59c0f80d81fdf'
  'hold-pr138-83be0b74b3-br.json' = '354ce323f532aa39f46ba55e4ef5bf555b719742ab75b0325dd268399c397420'
  'hold-pr139-322f364b7c-br.json' = 'd4255c845f36c086266bb40c955baa176d00c394f023d9aad0070f52f1e82d06'
  'hold-pr140-4f224c9eb9-br.json' = '37ee873e1670381581a29147050592468d1d85cf407886c88768687ad49c3bf1'
  'hold-pr141-0bad6d4fbb-br.json' = '5460e85a69566a0b1771597e8747174e5411cb1336ee096ad4dc41ccce5b697b'
  'hold-pr143-151f329bf6-br.json' = '0b19b4df6efa66ccf9ceb641ae0c515793eff8d8cef8a4bef2f2df239179d96c'
  'hold-pr148-23f3b984eb-br.json' = '13e9c3c531b9606145c33b61d334516737146fb65980e50072740939d1fe1b21'
  'hold-pr153-cc85654d0e-br.json' = 'cd60b1ac710aa6dd8357cf9b52577f8776eca8c059d995297833b48fb7bc4d3f'
  'hold-pr156-d9d4e3f697-br.json' = 'd95d2cf2696d37a390b1f6a8dbbe59390ce59c302160195daadde5b72ad86a57'
  'hold-pr157-ef2d21b1ad-br.json' = '5ee4ac4b188950c7f354226ca42dbca6a39580b9b31a0138dc7b01f8437465f5'
  'hold-pr158-c26f0c3a6f-br.json' = '66ec6511f150082f2525d361b6ab4692977a0d807e349fec8dd84adf79c7a3fd'
  'hold-pr159-a1a1a76c34-br.json' = '1d57e5b00526314a68a244eeeea4fa319fb3d2caedf47edee4e6500f93f6fae1'
  'hold-pr160-29db7fd0e7-br.json' = '8f31f975514766c11a0aab82f6415fa5a747c5116f1211b67cb7e5195150a92f'
  'hold-pr161-39d66b242c-br.json' = '003d1c1d39130ca087f284216562677629443e66a0b93a90c240c6fc73a4d8e5'
  'hold-pr162-2b66e23fd1-br.json' = 'e55f5fc2950cb70dbbb99fb496a706108a4cffc87288ac4142d6dff589a94cd7'
  'hold-pr163-5ca308dbde-br.json' = 'bee6a347bbb93dc8e3892fbe2a157439ed64cd53288a6478271b9a714eecfdbc'
  'hold-pr165-ef0bc16462-br.json' = '41ed668a517b40b87917f77e39e161e57e8684f20c0a2f102d3045206b6fd746'
  'hold-pr173-3a11c371df-br.json' = '15a2720cb1762611d07f7f6d84cb9685b512fef7a8f418c25a01a8a55cd52702'
  'hold-pr174-985537d533-br.json' = 'c958df1adbc2700271822d8ffd98c7089b3b45027fea658d6b806e619bccdb12'
  'hold-pr22-8b2424b6de-br.json' = '627154125c94b6b88e5c8ffd275964d028344b14efd409679b6a476bcbc9eb60'
  'hold-pr23-8f7b1ec2b2-br.json' = '703321ce2aa0756c99adc3a1668b82a429fc2043b1cf6c7d68a39bf3da91600a'
  'hold-pr24-42276313b7-br.json' = 'a8220db5e349255185b8ec4c16307f730a39a11422459f515457c27a8a29febc'
  'hold-pr3-0676e12ecb-br.json' = '4485a361d1c7a3da3f8033365f2845da949206d18df363dca78bc115bb7404cf'
  'hold-pr30-6e9c10744a-br.json' = '44670f899ca34e99ea60f2182adc3b0c8a2ebe0873f92e37b49bf2159164988b'
  'hold-pr34-60069d9d72-br.json' = 'accd69b7cd7cde9cfea5a4ba3cc24bb323c084b96e20a468253ebe2002f88ada'
  'hold-pr35-ad5500bfbe-br.json' = '67a122c318064d95bb882b925b804f34899037cc9c4fa67149732b4ca31ba4fd'
  'hold-pr36-9c78f0b811-br.json' = '10efaa655d23abd4043443bf097c502e05a7689fed5d743483e3d1d23667cec8'
  'hold-pr37-4c316f2303-br.json' = '4ac1b2540c0d53055964b27204ae919ae279ebdbab26c44b3a88404f3dc6999c'
  'hold-pr38-b2f717396c-br.json' = '4ab4a68a6b760f4d77038521aaa6ca91266ccbea34209fc3a6e3e8d2f0713ae9'
  'hold-pr40-b4ef7356ef-br.json' = 'e49c34725bc223fb26dbe35133874700db519ba4df65957f68a60f24c1c74510'
  'hold-pr41-a746005dd7-br.json' = 'cdc4a25b4bf392611d07aef1c11076b58192a95150a551381257193c80b7c347'
  'hold-pr42-8ce10eb2aa-br.json' = '2ce469f0dd2bd028e2fbac90d60ad4b95d064c74883fe95cfcc2bdfe1ff28cff'
  'hold-pr49-0f66a6e4e4-br.json' = '263866c17fba8986d0ddc3af2c1a9f8963d9e6bebdc45264046145a1678ba27a'
  'hold-pr50-9fffdd8b5f-br.json' = '9f496f6cdfdd629ee44e6a2c03943502b01ffc551401c7a16cbfdd48541a9f16'
  'hold-pr58-0b5ddfc7db-br.json' = '520dd736e3ced4781981e3868d6d1ae1bd32e4e07560d70010f8d9bc49be5314'
  'hold-pr63-60e0222b87-br.json' = 'beae6d957d46bb91e531149ae0a4f5ead5d411e385363a82e60c8997bb0268a1'
  'hold-pr7-5141d17fb3-br.json' = '0679c12f879dbfa3ddb9bd5d4cf88f6c0c73cb7fb5fd3dd7f80a2797ef056c2f'
  'hold-pr73-7ae22b50bb-br.json' = 'd810e41da6668fea4f98546f4ae8f261720d619e043ce77142329d3d520bd5f0'
  'hold-pr75-494da46127-br.json' = '07321e9b10e7d231ef3eb5093c75cdd0f5fbcfd5d3e02966ea488f0c1fa0942d'
  'hold-pr78-5b3faa3c24-br.json' = '5f6ca1d095625790bf47b6634b8d8e9613bfd4d031effd2aa038d7fd97ffd11d'
  'hold-pr79-a4e0f1a5b4-br.json' = '1c0992e42c83694267ad0c049f59c21bd1a4db2c8b7e69873df8261cb5e9d3da'
  'hold-pr80-49fab8dd13-br.json' = 'b537a550e44c97880eb9560fc24b745b3ede959fa293f32a7d86296f8aefe6c3'
  'hold-pr81-b26cd6ecbb-br.json' = '0ac09e42caa009918bd896fa99400470fbc11d02eea82cf91dc54d73cab22224'
  'hold-pr82-bfadcb32c2-br.json' = 'b17f930835a742bafe16f7049f155fcbaf2531ce0ecf5c166d76395af7c3c8c9'
  'hold-pr83-5a283901ed-br.json' = '3c214a7b21ed451ef8395ff2c5130bb0c43d0c85547a6a06a5bf574e827a37c7'
  'hold-pr84-e6d9a2511b-br.json' = 'ddf430be64abde61ea979377e94cbdab5de66fc198704a237cf64e1b24ffcfff'
  'hold-pr85-fdd6feda9f-br.json' = '1fe4ac3dd2ec38bc0263adfc4364b8426e31bbe25ec558ab890e71a6915b98db'
  'hold-pr86-0ab3ccf4c8-br.json' = 'bf15506ff93d91e620371d8f5869c2342f701a299b31b1e65e34e1fb523190be'
  'hold-pr87-0bb9846590-br.json' = '531e152e364b09482a5c556168cffe38af281b12adc8c56c339c0f6a5b7b1ad3'
  'hold-pr88-1dcaa72f29-br.json' = 'cca08071e25dc71e8291f5203dc69bdb4ee2463dd402255c0eb2a1be10c6db31'
  'hold-pr89-a08255b29d-br.json' = '677c974873a5029444a0cc70a4001e107c707379d700dcb35885dc507704e737'
  'hold-pr90-69b2f3c69b-br.json' = '4c078e7969e38f23eff5214a41fa6a9aa832d87671e1cc2db64960fdb2f4ad57'
  'hold-pr91-ef5a1759ed-br.json' = '07e567ab212b1ffbdd55246dddfc5f8e26f2ab8a6063e4301190da8af49ec17f'
  'hold-pr92-3e6953ea62-br.json' = '5cf1fbfde522c4271b14ea71807e9067e42ee025c7f9cc9478fe53f4af98fc94'
  'hold-pr93-4a18759197-br.json' = 'b18729db8c6060982ad508020f1dbfba23c52360169b64918c1a5011034f4041'
  'hold-pr94-d19a61020a-br.json' = '01acd288f9df4ae915ec52617bd3b5e3d94b9b3ecd6fdb29649d213e30f2c27a'
  'hold-pr95-b245b3b85e-br.json' = 'c48958e6549def8652e0bc99705e5bb65e927134982eae9030ca497476fad2e0'
  'hold-pr96-bfa48d9807-br.json' = 'bf380e218d38791d43e3ddda68768639cb67df2632f09e0ff022836976a3cec0'
  'hold-pr97-7417af92c5-br.json' = '24739c4a83be39d15d02983f354c1f32f84f64c1797f2631b504e1f85386e704'
  'hold-pr98-d4727ff4df-br.json' = 'b4b70e0dd9414c559201120bdbf35082b7b40ad2c77844903d862d0e66a8a721'
  'hold-pr99-608ae8f994-br.json' = 'a76506eab22ce86aef45c46b969f2f8cab0cf60d89c0aebcb7ffe4e7d74f0e8c'
}
if (-not (Test-Path -LiteralPath $dst -PathType Container)) { Write-Output "STOP: $dst missing"; exit 3 }
# verify every source first; copy nothing unless all 96 match
foreach ($n in $want.Keys) {
  $p = Join-Path $src $n
  if (-not (Test-Path -LiteralPath $p -PathType Leaf)) { Write-Output "STOP: missing $n"; exit 4 }
  $h = (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLower()
  if ($h -ne $want[$n]) { Write-Output "STOP: sha mismatch $n"; exit 5 }
}
$copied = 0; $skipped = 0
foreach ($n in $want.Keys) {
  $t = Join-Path $dst $n
  if (Test-Path -LiteralPath $t) {
    $th = (Get-FileHash -LiteralPath $t -Algorithm SHA256).Hash.ToLower()
    if ($th -eq $want[$n]) { $skipped++; continue }
    Write-Output "STOP: $n exists with different content; not overwritten"; exit 6
  }
  Copy-Item -LiteralPath (Join-Path $src $n) -Destination $t
  $th = (Get-FileHash -LiteralPath $t -Algorithm SHA256).Hash.ToLower()
  if ($th -ne $want[$n]) { Write-Output "STOP: readback mismatch $n"; exit 7 }
  $copied++
}
Write-Output "OK copied=$copied already_present=$skipped total=$($want.Count)"
exit 0
