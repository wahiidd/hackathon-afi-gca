import { I18nService } from '../../core/services/i18n.service';
import { Component, ElementRef, inject, signal, viewChild } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { UiStateService } from '../../core/services/ui-state.service';
import { ZoneFilterService } from '../../core/services/zone-filter.service';
import { InventoryService } from '../../core/services/inventory.service';

export interface ChatMessage {
  id: string;
  sender: 'user' | 'dalila';
  text?: string;
  texts?: string[];
  chips?: string[];
  highlight?: string;
  timestamp: Date;
  feedback?: 'like' | 'dislike' | null;
}

@Component({
  selector: 'app-dalila-chat',
  imports: [CommonModule, FormsModule],
  templateUrl: './dalila-chat.html',
})
export class DalilaChat {
  protected readonly i18n = inject(I18nService);
  protected readonly ui = inject(UiStateService);
  protected readonly filters = inject(ZoneFilterService);
  protected readonly inventory = inject(InventoryService);

  protected readonly messages = signal<ChatMessage[]>([]);
  protected readonly userInput = signal('');
  protected readonly isTyping = signal(false);

  private readonly chatEnd = viewChild<ElementRef<HTMLElement>>('chatEnd');

  protected startNewConversation(): void {
    this.messages.set([]);
    this.userInput.set('');
  }

  protected goToMap(): void {
    this.ui.tab.set('zones');
  }

  protected sendQuickPrompt(promptKey: 'zones' | 'lots' | 'procedure' | 'prix'): void {
    switch (promptKey) {
      case 'zones':
        this.askQuestion('Zones disponibles ?', [
          "Bonjour, je suis Dalila, l'assistante de l'AFI. Pour vous orienter vers la zone qui correspond le mieux à votre projet, j'ai besoin de préciser votre recherche.",
          'Quel est le gouvernorat ou la région qui vous intéresse en priorité ?',
        ], ['Grand Tunis', 'Sfax', 'Kairouan', 'Bizerte', 'Autres régions']);
        break;

      case 'lots':
        this.askQuestion('Lots disponibles ?', [
          "Bonjour, je suis Dalila, l'assistante de l'AFI. Pour vous orienter vers les zones industrielles qui correspondent le mieux à votre projet, j'ai besoin de préciser un peu votre recherche.",
          'Dans quelle région ou gouvernorat souhaiteriez-vous implanter votre projet ?',
        ], ['Grand Tunis', 'Cote Centrale', 'Cote Littorale', 'Peu importe']);
        break;

      case 'procedure':
        this.askQuestion("Procédure d'acquisition ?", [
          "La procédure d'acquisition d'un lot industriel se déroule en plusieurs étapes clés :",
          "1. Dépôt de la demande : Vous devez déposer un dossier complet au gouvernorat compétent (au nom du président du comité régional de suivi des zones industrielles).\n\nLe formulaire de demande est disponible sur le site officiel de l'AFI (www.afi.nat.tn/fr/nos-services/).",
          "2. Examen : Le comité régional examine votre projet technique et financier puis émet un avis.",
          "3. Décision d'attribution : Si le dossier est favorable et le lot disponible, l'attribution est validée par le conseil d'administration de l'AFI.",
          "4. Signature du contrat : Établissement du contrat de vente avec engagement de mise en valeur dans les délais impartis.",
        ]);
        break;

      case 'prix':
        this.askQuestion('Prix des lots ?', [
          'Les prix varient selon la localisation et les caractéristiques de chaque zone industrielle.',
          "Ils s'échelonnent actuellement de 20 DT/m² (dans certaines zones de développement régional comme Hajeb Laayoun ou Gaafour) jusqu'à 100 DT/m² dans les zones du Grand Tunis ou à forte demande.",
          'Pour vous orienter plus précisément, quel gouvernorat ou région privilégiez-vous pour votre projet ?',
        ], ['Grand Tunis', 'Cote Centrale', 'Cote Littorale', 'Peu importe'], 'Hajeb Laayoun');
        break;
    }
  }

  protected selectChip(chip: string): void {
    this.askFollowUp(chip);
  }

  protected onSubmit(): void {
    const text = this.userInput().trim();
    if (!text) return;
    this.userInput.set('');
    this.processUserMessage(text);
  }

  protected setFeedback(msg: ChatMessage, type: 'like' | 'dislike'): void {
    msg.feedback = type;
  }

  private askQuestion(questionText: string, dalilaReplies: string[], chips?: string[], highlight?: string): void {
    const userMsg: ChatMessage = {
      id: `user-${Date.now()}`,
      sender: 'user',
      text: questionText,
      timestamp: new Date(),
    };

    const dalilaMsg: ChatMessage = {
      id: `dalila-${Date.now() + 1}`,
      sender: 'dalila',
      texts: dalilaReplies,
      chips: chips,
      highlight: highlight,
      timestamp: new Date(),
    };

    this.messages.update((list) => [...list, userMsg, dalilaMsg]);
    this.scrollToBottom();
  }

  private askFollowUp(chip: string): void {
    const userMsg: ChatMessage = {
      id: `user-${Date.now()}`,
      sender: 'user',
      text: chip,
      timestamp: new Date(),
    };

    let replyTexts: string[] = [];
    let nextChips: string[] | undefined;

    switch (chip) {
      case 'Grand Tunis':
        replyTexts = [
          "Dans le Grand Tunis, l'AFI dispose de plusieurs zones industrielles stratégiques :",
          "• Ariana Aéroport (Ariana) : Proximité immédiate de l'aéroport Tunis-Carthage (3.5 km), prix indicatif 100 DT/m², 128 lots.\n• El Agba (Tunis) : Lots de 11 000 m² à 12 000 m², idéal pour logistique et industrie légère.\n• Kalaat El Andalous (Ariana) : Lots disponibles de 1 380 m² à 2 600 m².\n• Mghira 1, 2 et 3 (Ben Arous) : Pôle industriel majeur du sud de Tunis.",
          "Souhaitez-vous voir ces zones sur la carte ou consulter un lot précis ?",
        ];
        nextChips = ['Voir sur la carte', 'Ariana Aéroport', 'Kalaat El Andalous', 'El Agba'];
        break;

      case 'Kairouan':
        replyTexts = [
          "Dans le gouvernorat de Kairouan, bénéficiant des avantages de la Zone de développement régional (Zone 1 - 65% d'avantages) :",
          "• Kairouan II : Superficie totale aménagée avec lots de 3 500 m² disponibles.\n• Sbikha 1 : Pôle agro-alimentaire et mécanique avec accès direct aux voies rapides.",
          "Les prix y sont très compétitifs (dès 35 DT/m² avec déductions fiscales).",
        ];
        nextChips = ['Voir sur la carte', 'Détails des incitations'];
        break;

      case 'Bizerte':
        replyTexts = [
          "Dans le gouvernorat de Bizerte :",
          "• Utique : Zone industrielle moderne à 25 minutes de Tunis, accès autoroute A4, lots jusqu'à 12 000 m².\n• Menzel Bourguiba : Pôle sidérurgique et naval de premier plan.",
        ];
        nextChips = ['Voir Utique sur la carte', 'Lots disponibles'];
        break;

      case 'Sfax':
        replyTexts = [
          "À Sfax, métropole économique du centre-sud :",
          "• Sfax Poudrière & Agareb : Espaces industriels pour mécanique, emballage et transformation agro-alimentaire.",
        ];
        nextChips = ['Voir sur la carte'];
        break;

      case 'Voir sur la carte':
      case 'Voir Utique sur la carte':
        this.goToMap();
        return;

      default:
        replyTexts = [
          `Merci pour cette précision (${chip}). Nos équipes de l'AFI vous recommandent de consulter les fiches détaillées correspondantes sur la carte interactive pour visualiser les plans de lotissement et les commodités disponibles.`,
        ];
        break;
    }

    const dalilaMsg: ChatMessage = {
      id: `dalila-${Date.now() + 1}`,
      sender: 'dalila',
      texts: replyTexts,
      chips: nextChips,
      timestamp: new Date(),
    };

    this.messages.update((list) => [...list, userMsg, dalilaMsg]);
    this.scrollToBottom();
  }

  private processUserMessage(text: string): void {
    const lower = text.toLowerCase();
    const userMsg: ChatMessage = {
      id: `user-${Date.now()}`,
      sender: 'user',
      text: text,
      timestamp: new Date(),
    };

    this.messages.update((list) => [...list, userMsg]);
    this.isTyping.set(true);

    setTimeout(() => {
      let reply: string[] = [];
      let chips: string[] | undefined;

      if (lower.includes('zone') && (lower.includes('disponible') || lower.includes('liste'))) {
        reply = [
          "L'AFI gère 50 zones industrielles réparties sur les 24 gouvernorats tunisiens.",
          "Quel gouvernorat vous intéresse en particulier ?",
        ];
        chips = ['Grand Tunis', 'Kairouan', 'Bizerte', 'Sfax', 'Zaghouan'];
      } else if (lower.includes('prix') || lower.includes('cout') || lower.includes('tarif')) {
        reply = [
          "Les prix au m² sont fixés par l'AFI et homologués par le ministère. Ils varient de 20 DT/m² dans les zones d'aménagement régional jusqu'à 100 DT/m² dans le Grand Tunis.",
        ];
        chips = ['Grand Tunis', 'Cote Centrale', 'Cote Littorale'];
      } else if (lower.includes('lot')) {
        reply = [
          "326 lots sont actuellement répertoriés dans l'inventaire actif de l'AFI, allant de 1 000 m² à plus de 25 000 m² pour les grands projets industriels.",
        ];
        chips = ['Grand Tunis', 'Voir les enchères'];
      } else if (lower.includes('procédure') || lower.includes('achat') || lower.includes('dossier')) {
        reply = [
          "Pour acquérir un lot AFI :",
          "1. Déposez un dossier complet auprès du gouvernorat concerné (Commission régionale d'attribution).",
          "2. Étude du projet par la commission technique.",
          "3. Décision d'attribution et contractualisation avec l'AFI.",
        ];
      } else {
        reply = [
          `Je prends note de votre demande concernant "${text}".`,
          "En tant que conseillère virtuelle de l'AFI, je peux vous guider sur les disponibilités de lots, les prix au m², les commodités (eau, électricité, gaz, assainissement) et les avantages fiscaux régionaux.",
          "Souhaitez-vous préciser votre secteur d'activité ou la région cible ?",
        ];
        chips = ['Zones disponibles', 'Prix des lots', 'Procédure d\'acquisition'];
      }

      const dalilaMsg: ChatMessage = {
        id: `dalila-${Date.now() + 1}`,
        sender: 'dalila',
        texts: reply,
        chips: chips,
        timestamp: new Date(),
      };

      this.isTyping.set(false);
      this.messages.update((list) => [...list, dalilaMsg]);
      this.scrollToBottom();
    }, 400);
  }

  private scrollToBottom(): void {
    setTimeout(() => {
      this.chatEnd()?.nativeElement?.scrollIntoView({ behavior: 'smooth' });
    }, 50);
  }
}
