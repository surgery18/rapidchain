contract GameScore {
    public Map<String, Integer> scores;

    event ScoreSubmitted(String player, Integer score);

    // Only the APP can submit scores (to verify logic on backend)
    function submitScore(String player, Integer score) app {
        this.scores[player] = score;
        emit ScoreSubmitted(player, score);
    }

    // Anyone can check a score
    function getScore(String player) public returns (Integer) {
        return this.scores[player];
    }
}
