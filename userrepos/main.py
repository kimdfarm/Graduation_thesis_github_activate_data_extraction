import pandas as pd
import repos
import repocommit
import contributors
import issuecomment
import pullcomment
import language
import workflows
import time
names = ["torvalds", "gvanrossum", "mojombo", "ai7dnn", "kimdfarm"]
for name in names:
    repos.get_github_repositories(name)
    repocommit.commit_message(name)
    contributors.contributors_message(name)
    issuecomment.issue_comment_message(name)
    pullcomment.pr_comment_message(name)
    language.get_github_languages(name)
    workflows.actions_workflows_message(name)
    time.sleep(1)

