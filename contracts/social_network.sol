contract SocialNetwork {
    public Map<Integer, String> posts;
    public Map<Integer, String> authors;
    public Integer nextId = 0;

    event Posted(String author, Integer id);
    event Deleted(Integer id);

    // Only a logged-in USER can post
    function post(String content) user {
        this.posts[this.nextId] = content;
        // msg.sender is a Principal object, but we can store its ID (string)
        // In this language, assignment might auto-convert or we rely on the VM
        this.authors[this.nextId] = msg.sender; 
        emit Posted(msg.sender, this.nextId);
        this.nextId = this.nextId + 1;
    }

    // Only the APP (backend) can delete posts (moderation)
    function deletePost(Integer id) app {
        this.posts[id] = "[DELETED]";
        emit Deleted(id);
    }
    
    function getPost(Integer id) public returns (String) {
        return this.posts[id];
    }
}
