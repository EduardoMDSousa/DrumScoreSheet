# Links and project details for DrumScoreSheet.
#
# Every external link used by the application (manual, About dialog, update
# check, installer web site) is defined here, so there is only one place to
# change if the project moves to another host or repository.

PROJECT_USER = "EduardoMDSousa"
PROJECT_NAME = "DrumScoreSheet"
PROJECT_BRANCH = "main"

PROJECT_HOME = "https://github.com/%s/%s" % (PROJECT_USER, PROJECT_NAME)
PROJECT_LABEL = "github.com/%s/%s" % (PROJECT_USER, PROJECT_NAME)

# The manual is written in docs/wiki/ of the repository. The same files can be
# copied to the GitHub Wiki; WIKI_URL points there when it is enabled.
DOCS_URL = "%s/blob/%s/docs/wiki/Home.md" % (PROJECT_HOME, PROJECT_BRANCH)
DOCS_LABEL = "docs/wiki/Home.md"
WIKI_URL = PROJECT_HOME + "/wiki"
ISSUES_URL = PROJECT_HOME + "/issues"
RELEASES_URL = PROJECT_HOME + "/releases/latest"

# Raw file read by Help > Check for updates. It must contain a line such as
# DB_VERSION_STRING = '1.0.0'. Set to None to disable the update check.
VERSION_CHECK_URL = ("https://raw.githubusercontent.com/%s/%s/%s/src/DBVersionNum.py"
                     % (PROJECT_USER, PROJECT_NAME, PROJECT_BRANCH))

# Upstream project that DrumScoreSheet is based on (kept for attribution).
UPSTREAM_NAME = "DrumBurp"
UPSTREAM_AUTHOR = "Michael Thomas"
UPSTREAM_HOME = "https://github.com/Whatang/DrumBurp"
UPSTREAM_WIKI = "https://github.com/wachin/DrumBurp/wiki"
