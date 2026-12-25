"""Student workspace. Inference never changes applications or faculty rankings."""
from django.shortcuts import render
from django.views.decorators.cache import never_cache

from .intelligence import generate, github_report, resume_report, similarities
from .matching import match_student, requirements_for, skill_levels_for
from .models import Opportunity, Skill, User
from .views import role_required

TOOLS = {
    "matches": "Hybrid matches", "resume": "Résumé review", "github": "GitHub",
    "coach": "Career assistant", "interview": "Mock interview",
}


def describe(opportunity):
    return {
        "title": opportunity.title, "description": opportunity.description[:1200],
        "deadline": str(opportunity.deadline),
        "skills": [r.skill.name for r in opportunity.requirements.all()],
    }


def retrieve(user, opportunities, query):
    levels = skill_levels_for(user)
    rows = []
    for item in opportunities:
        result = match_student(requirements_for(item), user, levels)
        facts = describe(item)
        facts["gaps"] = [s.name for s in result.skills if s.status != "matched"]
        rows.append({"item": item, "facts": facts, "exact": result.score})
    scores, method = similarities(query, [
        " ".join([r["facts"]["title"], *r["facts"]["skills"], r["facts"]["description"]])
        for r in rows
    ])
    for row, score in zip(rows, scores):
        row["similarity"] = score
        exact = row["exact"]
        row["score"] = score if exact is None else round(.7 * exact + .3 * score)
    return sorted(rows, key=lambda r: r["score"], reverse=True), method


def interview(request, target, profile, answer):
    key = "practice"
    state = request.session.get(key, {})
    if state.get("target") != target or request.POST.get("restart"):
        state = {"target": target, "history": []}
    history = state["history"]
    if (answer and state.get("question") and len(history) < 3
            and request.POST.get("step") == str(len(history))):
        history.append({"question": state.pop("question"), "answer": answer})
    if len(history) == 3:
        if "feedback" not in state:
            state["feedback"] = generate(
                "Give one strength and one actionable correction for each answer. "
                "End with a specific practice exercise.", state)
        state["tips"] = [
            f"Answer {i}: " + ("Add a concrete example and explain the result."
                               if len(pair["answer"].split()) < 30 else
                               "Check that your answer names your role and a measurable outcome.")
            for i, pair in enumerate(history, 1)
        ]
    elif not state.get("question"):
        focus = ", ".join(target["skills"][:3]) or target["title"]
        prompts = [
            f"Which project best prepares you for {target['title']} and why?",
            f"How would you apply {focus} to a practical problem in this role?",
            "Describe a design trade-off in your solution. How would you test it?",
        ]
        question = generate("Ask only one new interview question. Focus on: "
                            + prompts[len(history)], {"profile": profile, "session": state})
        state["question"] = question or prompts[len(history)]
        state["generated"] = bool(question)
    request.session[key] = state
    return state


@never_cache
@role_required(User.Role.STUDENT)
def career(request):
    tool = request.GET.get("tool", "matches")
    if tool not in TOOLS:
        tool = "matches"
    user = request.user
    profile = getattr(user, "profile", None)
    bio = " ".join([
        *user.student_skills.values_list("skill__name", flat=True),
        profile.interests if profile else "",
        *[p.title + " " + p.description[:450] for p in user.projects.all()[:5]],
        *user.certifications.values_list("title", flat=True)[:10],
    ]).strip()[:3000]
    options = list(Opportunity.objects.is_open().prefetch_related(
        "requirements__skill").order_by("deadline", "pk"))
    context = {"tools": TOOLS, "tool": tool, "options": options, "title": TOOLS[tool]}
    if request.method == "POST":
        target = next((o for o in options if str(o.pk) == request.POST.get("target")), None)
        context["selected"] = target
        value = request.POST.get("value", "").strip()[:1500]
        summary = output = ""
        if tool == "matches":
            if bio:
                context["rows"], context["method"] = retrieve(user, options, bio)
            else:
                summary = "Add skills, interests or projects to your profile first."
        elif tool == "coach" and value:
            rows, method = retrieve(user, options, value)
            sources = sorted(rows, key=lambda r: r["similarity"], reverse=True)[:3]
            context.update(rows=sources, method=method)
            output = generate("Answer the career question using only the profile and sources. "
                              "Cite opportunities by [number]. Mention any skill gaps.",
                              {"question": value, "profile": bio, "sources": {
                                  str(i): row["facts"] for i, row in enumerate(sources, 1)}})
            if not output:
                summary = "Generation unavailable. Review the retrieved opportunities below."
        elif tool == "coach":
            summary = "Enter a career question."
        elif not target:
            summary = "Choose an open opportunity."
        elif tool == "resume":
            names = Skill.objects.values_list("name", flat=True)
            summary, output = resume_report(profile, names, describe(target))
        elif tool == "github":
            summary, output = github_report(value, describe(target))
        else:
            context["practice"] = interview(request, describe(target), bio, value)
        context.update(summary=summary, output=output)
    return render(request, "career.html", context)
