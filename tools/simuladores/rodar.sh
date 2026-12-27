#!/bin/bash
# uso: rodar.sh <App.app> <pasta de saida> <sufixo> <nome do aparelho>...   (macOS com Xcode)
APP="$1"; OUT="$2"; SUF="$3"; shift 3; mkdir -p "$OUT"
ID=com.igortorres.eggsplash
for D in "$@"; do
  U=$(xcrun simctl list devices available -j | python3 -c "import json,sys
d=json.load(sys.stdin)['devices'];L=[(r,x['udid']) for r in d for x in d[r] if x['name']==sys.argv[1] and 'iOS' in r]
print(sorted(L)[-1][1] if L else '')" "$D")
  if [ -z "$U" ]; then # cria o aparelho se o tipo existir
    U=$(xcrun simctl create "$D" "$D" 2>/dev/null | tail -1)
  fi
  if [ -z "$U" ]; then echo "::warning::sem simulador: $D"; continue; fi
  F="$OUT/$(echo "$D" | tr ' ' '_')$SUF"
  xcrun simctl boot "$U"; xcrun simctl bootstatus "$U" -b >/dev/null
  xcrun simctl install "$U" "$APP" && xcrun simctl launch "$U" $ID
  sleep 9;  xcrun simctl io "$U" screenshot "$F-1-inicio.png"
  sleep 15; xcrun simctl io "$U" screenshot "$F-2-jogo.png"
  xcrun simctl launch "$U" com.apple.Preferences >/dev/null; sleep 5
  xcrun simctl launch "$U" $ID; sleep 4; xcrun simctl io "$U" screenshot "$F-3-voltou.png"
  xcrun simctl spawn "$U" launchctl list | grep -q $ID && echo "$D$SUF: OK, rodando" || echo "::error::$D$SUF: o app fechou"
  xcrun simctl shutdown "$U"
done
