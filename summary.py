from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

def summarize_transcript(chunks):
    """
    Takes a list of transcript chunks and returns one final summarized text
    using a Hugging Face LLM through LangChain prompts.
    """



    llm = HuggingFaceEndpoint(
        repo_id='meta-llama/Llama-3.1-8B-Instruct',
        task='summarization',
    )
#     model = ChatGoogleGenerativeAI(
#     model="gemini-2.5-flash",
# )
    model = ChatHuggingFace(llm=llm)

    chunk_prompt = PromptTemplate(
        input_variables=["chunk"],
        template=(
            "You are an AI assistant. Summarize the following part of a transcript "
            "in 3-5 bullet points, keeping it clear and concise.\n\n"
            "Transcript part:\n{chunk}\n\nSummary:" 
            "To not mention if if you do not get the transcript just skip it"
        )
    )

    final_prompt = PromptTemplate(
        input_variables=["summaries"],
        template=(
            "Combine the following short summaries into a single, coherent, and concise "
            "summary of around 150 words. Avoid repetition and maintain logical flow.\n\n"
            "Chunk summaries:\n{summaries}\n\nFinal summary:"
            "Just give the final summary only no extra text of your process."
            "To not mention if if you do not get the transcript just skip it"
        )
    )

    # Summarize each chunk
    chunk_summaries = []
    for i, chunk in enumerate(chunks):
        print(f"Processing chunk {i+1}/{len(chunks)} ...")
        prompt_text = chunk_prompt.format(chunk=chunk)
        try:
            result = model.invoke(prompt_text)
            summary_text = result.content if hasattr(result, "content") else str(result)
            chunk_summaries.append(summary_text.strip())
        except Exception as e:
            print(f"Error summarizing chunk {i+1}: {e}")
            chunk_summaries.append("")

    # Combine all chunk summaries
    combined_text = "\n\n".join(chunk_summaries)
    print("\nCombining all summaries into final summary...")

    final_prompt_text = final_prompt.format(summaries=combined_text)
    try:
        final_result = model.invoke(final_prompt_text)
        final_summary = final_result.content if hasattr(final_result, "content") else str(final_result)
    except Exception as e:
        print(f"Error generating final summary: {e}")
        final_summary = ""

    return final_summary.strip()

