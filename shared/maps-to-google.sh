#!/usr/bin/env bash
# Opens map links in Google Maps in the default browser, instead of a maps app.
# Apps such as GNOME Calendar and Contacts open addresses as maps: or geo: links and hand
# them to whatever is registered for those schemes; setup scripts register this as that
# handler (see install_maps_handler in cachyos/setup-cachyos.fish).
#   maps:q=Willis%20Tower%20Chicago  →  Google Maps search for that address
#   geo:41.8789,-87.6359             →  Google Maps at those coordinates
uri="$1"
case "$uri" in
  maps:*) q="${uri#maps:}"; q="${q#q=}" ;;          # already URL-encoded
  geo:*)  q="${uri#geo:}";  q="${q%%[;?]*}" ;;      # lat,lon (drop ;u= and ?z= parts)
  *)      echo "maps-to-google: not a maps: or geo: link: $uri" >&2; exit 1 ;;
esac
exec xdg-open "https://www.google.com/maps/search/?api=1&query=${q}"
