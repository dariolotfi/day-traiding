export default function DisclaimerBar() {
  return (
    <div className="bg-amber-500/10 text-amber-200">
      <p className="container-page py-2 text-center text-xs leading-5">
        Educational software, not financial advice. Trading involves substantial risk of loss.{" "}
        <a href="/legal/risk-disclosure" className="underline underline-offset-2 hover:text-amber-100">
          Read the full risk disclosure
        </a>
        .
      </p>
    </div>
  );
}
