ITERATIONS=20
chmod +x ./experiment.sh

echo "Starting Experiment: $ITERATIONS runs of Clean, $ITERATIONS runs of Adblock across 3 websites."

for i in $(seq 1 $ITERATIONS); do
    for SITE_INFO in "lifehacker|https://lifehacker.com/" "dailymail|https://www.dailymail.co.uk/home/index.html" "amazon|https://www.amazon.com/"; do
        
        SITE="${SITE_INFO%%|*}"
        URL="${SITE_INFO##*|}"
        
        echo "================================================="
        echo "Iteration $i of $ITERATIONS: $SITE - CLEAN"
        ./experiment.sh clean "$SITE" "$URL"
        sleep 5 
        
        echo "Iteration $i of $ITERATIONS: $SITE - ADBLOCK"
        ./experiment.sh adblock "$SITE" "$URL"
        sleep 5
    done
done

echo "All runs complete."